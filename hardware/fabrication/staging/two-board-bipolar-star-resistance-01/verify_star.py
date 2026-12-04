"""Estimate bipolar rail star-path DC resistance from a filled KiCad board, in milli-ohms."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pcbnew
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from shapely import Point, Polygon, contains_xy, get_parts, union_all

from hardware.fabrication.capture_partial_board import polygons


LAYERS = ("F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "In5.Cu", "In6.Cu", "B.Cu")
P19 = {
    "regulator_header": ("PWR_P19_SRC", ("P_U7", "1+2+3+9"), ("P_J2", "1")),
    "regulator_capacitor": ("PWR_P19_SRC", ("P_U7", "1+2+3+9"), ("P_C37", "1")),
    "capacitor": ("PWR_P19", ("E_C4", "1"), ("E_J3", "1")),
    "input": ("PWR_P19_SRC", ("E_J1", "1"), ("E_Q1", "3")),
    "common": ("/E_rail_disconnect/P19_COMMON", ("E_Q1", "1"), ("E_Q2", "1")),
    "output": ("PWR_P19", ("E_Q2", "3"), ("E_J3", "1")),
}
N19 = {
    "capacitor": ("PWR_N19", ("E_C8", "2"), ("E_J3", "3")),
    "input": ("PWR_N19_POST_NF", ("E_J1", "3"), ("E_Q3", "3")),
    "common": ("PWR_N19_BANK_COMMON", ("E_Q3", "1"), ("E_Q4", "1")),
    "output": ("PWR_N19", ("E_Q4", "3"), ("E_J3", "3")),
}
P12 = {
    "capacitor": ("PWR_P12", ("E_C12", "1"), ("E_J3", "4")),
    "input": ("PWR_P12_SRC", ("E_J1", "4"), ("E_Q5", "3")),
    "common": ("/E_rail_disconnect/P12_COMMON", ("E_Q5", "1"), ("E_Q6", "1")),
    "output": ("PWR_P12", ("E_Q6", "3"), ("E_J3", "4")),
}
N12 = {
    "capacitor": ("PWR_N12", ("E_C16", "2"), ("E_J3", "5")),
    "input": ("PWR_N12_POST_NF", ("E_J1", "5"), ("E_Q7", "3")),
    "common": ("PWR_N12_BANK_COMMON", ("E_Q7", "1"), ("E_Q8", "1")),
    "output": ("PWR_N12", ("E_Q8", "3"), ("E_J3", "5")),
}
RAILS = {"P19": P19, "N19": N19, "P12": P12, "N12": N12}
MODEL = (
    "Board-only DC sheet network across all eight layers. Plated lands locally "
    "equipotential, 25 um plated barrels, 1.6 mm stack with equal interlayer spacing. "
    "Each source or sink ties its own physical solder lands on the mounting face together. "
    "Omits package, solder, wire, contacts and thermal rise."
)


def polygon_field(native):
    return union_all([
        Polygon(part["outer"], part["holes"]).buffer(0)
        for part in polygons(native)
    ])


def board_geometry(board, net, source, sink):
    layers = {name: board.GetLayerID(name) for name in LAYERS}
    metal = {name: [] for name in LAYERS}
    barrels = {}
    terminals = {source: [], sink: []}
    remaining_pins = {label: set(label[1].split("+")) for label in terminals}
    pads = [pad for footprint in board.GetFootprints() for pad in footprint.Pads()]
    for item in [*board.GetTracks(), *pads]:
        if item.GetNetname() != net:
            continue
        surfaces = {}
        for name, layer in layers.items():
            if item.IsOnLayer(layer):
                outline = pcbnew.SHAPE_POLY_SET()
                item.TransformShapeToPolygon(outline, layer, 0, 1000, pcbnew.ERROR_OUTSIDE)
                outline.Simplify()
                surfaces[name] = polygon_field(outline)
                metal[name].append(surfaces[name])
        drill = 0
        if item.GetClass() == "PCB_VIA":
            drill = item.GetDrillValue()
        elif item.GetClass() == "PAD":
            hole = item.GetDrillSize()
            if hole.x != hole.y:
                raise ValueError("A slotted terminal needs a slot barrel model")
            drill = hole.x
            footprint = item.GetParentFootprint()
            for label, lands in terminals.items():
                if footprint.GetReference() == label[0] and item.GetNumber() in label[1].split("+"):
                    face = "B.Cu" if footprint.IsFlipped() else "F.Cu"
                    lands.append((face, surfaces[face]))
                    remaining_pins[label].discard(item.GetNumber())
        if drill:
            point = item.GetPosition()
            barrels[item.m_Uuid.AsString()] = (
                Point(point.x * 1e-6, point.y * 1e-6), drill * 1e-6, surfaces
            )

    for zone in board.Zones():
        if zone.GetIsRuleArea() or zone.GetNetname() != net:
            continue
        for name, layer in layers.items():
            if zone.IsOnLayer(layer):
                metal[name].append(polygon_field(zone.GetFilledPolysList(layer)))

    if any(remaining_pins.values()):
        raise ValueError(f"Missing terminal on {net}")
    merged = {name: union_all(parts) for name, parts in metal.items()}
    # Disjoint components in the XY union of all layers cannot share current.
    overlay = union_all(list(merged.values()))
    region = next(part for part in get_parts(overlay) if part.intersects(terminals[source][0][1]))
    if not all(region.intersects(land) for lands in terminals.values() for _, land in lands):
        raise ValueError(f"Terminal paths are disconnected on {net}")
    barrels = {uid: b for uid, b in barrels.items() if region.intersects(b[2]["F.Cu"])}
    holes = union_all([center.buffer(diameter / 2, quad_segs=24)
                       for center, diameter, _ in barrels.values()])
    copper = {name: shape.intersection(region).difference(holes)
              for name, shape in merged.items()}
    return region.bounds, copper, barrels, terminals


def mesh_network(bounds, copper, barrels, terminals, source, sink, pitch):
    """Discretize the native geometry once for independent manufacturing cases."""
    left, top, right, bottom = bounds
    xx, yy = np.meshgrid(np.arange(left + pitch / 2, right, pitch),
                         np.arange(top + pitch / 2, bottom, pitch))
    count = 0
    edges = []
    layer_edge_counts = []
    annuli = {}
    electrodes = {}
    for layer in LAYERS:
        inside = contains_xy(copper[layer], xx, yy)
        nodes = np.full(xx.shape, -1)
        nodes[inside] = np.arange(count, count + inside.sum())
        count += inside.sum()
        for first, second in ((nodes[1:], nodes[:-1]), (nodes[:, 1:], nodes[:, :-1])):
            both = (first >= 0) & (second >= 0)
            edges.append((first[both], second[both]))
        layer_edge_counts.append(sum(len(a) for a, _ in edges[-2:]))
        nodes, px, py = nodes[inside], xx[inside], yy[inside]
        for uid, (_, _, lands) in barrels.items():
            if layer in lands:
                annuli[layer, uid] = nodes[contains_xy(lands[layer], px, py)]
        for label, lands in terminals.items():
            cells = [nodes[contains_xy(land, px, py)] for face, land in lands if face == layer]
            if any(len(cell) == 0 for cell in cells):
                raise ValueError(f"Mesh failed to sample a physical land of {label}")
            if cells:
                electrodes[label] = np.concatenate(cells)

    # Locally short each annulus. The upper and lower faces retain finite
    # barrel resistance. Each package terminal is ideal across its own lands.
    node_map = np.arange(count)
    for cells in annuli.values():
        if len(cells):
            node_map[cells] = cells[0]
    for cells in electrodes.values():
        grouped = np.unique(node_map[cells])
        node_map[np.isin(node_map, grouped)] = grouped[0]
    start = node_map[electrodes[source][0]]
    end = node_map[electrodes[sink][0]]
    first = np.concatenate([node_map[a] for a, _ in edges])
    second = np.concatenate([node_map[b] for _, b in edges])
    vertical = []
    for uid, (_, diameter, _) in barrels.items():
        for layer_index, (upper, lower) in enumerate(zip(LAYERS, LAYERS[1:])):
            a = annuli.get((upper, uid), [])
            b = annuli.get((lower, uid), [])
            if len(a) and len(b):
                vertical.append((node_map[a[0]], node_map[b[0]], diameter, layer_index))
    first = np.r_[first, np.array([row[0] for row in vertical], dtype=int)]
    second = np.r_[second, np.array([row[1] for row in vertical], dtype=int)]
    topology = coo_matrix((np.ones(len(first)), (first, second)), shape=(count, count)).tocsr()
    _, groups = connected_components(topology, directed=False)
    if groups[start] != groups[end]:
        raise ValueError(f"Terminal paths disconnected at {pitch} mm mesh")
    use = np.flatnonzero((groups == groups[start]) & (np.arange(count) != end))
    injected = np.searchsorted(use, start)
    return count, first, second, use, injected, layer_edge_counts, vertical


def solve_construction(network, layer_copper_um, sheet_rho, barrel_rho, wall_mm,
                       interlayer_mm, mean_diameter_offset_mm=0.0):
    """Solve one stack case. Resistivities use ohm mm²/m and output uses milli-ohms."""
    count, first, second, use, injected, layer_edge_counts, vertical = network
    if len(layer_copper_um) != len(LAYERS) or len(interlayer_mm) != len(LAYERS) - 1:
        raise ValueError("Finished foil and centroid spacings must match the native layer count")
    if min(*layer_copper_um, *interlayer_mm, sheet_rho, barrel_rho, wall_mm) <= 0:
        raise ValueError("Construction dimensions and resistivities must be positive")
    sheet = np.repeat(np.asarray(layer_copper_um) / 1000 / sheet_rho, layer_edge_counts)
    barrel_g = []
    for _, _, diameter, layer_index in vertical:
        mean_diameter = diameter + mean_diameter_offset_mm
        if mean_diameter <= 0:
            raise ValueError("The barrel mean diameter must be positive")
        barrel_g.append(math.pi * mean_diameter * wall_mm / (interlayer_mm[layer_index] * barrel_rho))
    conductance = np.r_[sheet, barrel_g]
    matrix = coo_matrix((
        np.r_[conductance, conductance, -conductance, -conductance],
        (np.r_[first, second, first, second], np.r_[first, second, second, first]),
    ), shape=(count, count)).tocsr()
    currents = np.zeros(len(use))
    currents[injected] = 1
    return float(spsolve(matrix[use][:, use], currents)[injected])


def measure_mesh(bounds, copper, barrels, terminals, source, sink, pitch):
    network = mesh_network(bounds, copper, barrels, terminals, source, sink, pitch)
    rows = []
    for copper_um, temperature in ((35, 20), (70, 85)):
        rho = .01724 * (1 + .00393 * (temperature - 20))
        resistance = solve_construction(network, [copper_um] * 8, rho, rho, .025, [1.6 / 7] * 7)
        rows.append(dict(mesh_mm=pitch, copper_um=copper_um, temperature_C=temperature,
                         resistance_mohm=resistance))
    return rows


def run(board_path, rail, leg):
    board = pcbnew.LoadBoard(str(board_path))
    net, source, sink = RAILS[rail][leg]
    bounds, copper, barrels, terminals = board_geometry(board, net, source, sink)
    rows = []
    for pitch in (.12, .08, .05):
        rows.extend(measure_mesh(bounds, copper, barrels, terminals, source, sink, pitch))
    return dict(rail=rail, leg=leg, board_sha256=hashlib.sha256(board_path.read_bytes()).hexdigest(),
                kicad=pcbnew.GetBuildVersion(), net=net, source=source, sink=sink,
                model=MODEL, xy_bounds_mm=bounds, rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("leg", choices=P19)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rail", choices=RAILS, default="P19")
    args = parser.parse_args()
    if args.leg not in RAILS[args.rail]:
        parser.error(f"{args.leg} is unavailable on {args.rail}")
    args.output.write_text(json.dumps(run(args.board, args.rail, args.leg), indent=2) + "\n")
