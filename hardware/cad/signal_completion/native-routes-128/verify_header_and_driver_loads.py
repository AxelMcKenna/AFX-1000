"""Compare signal-board 5 V distribution with simultaneous LED and logic loads.

Run with Python containing pcbnew 10, numpy, scipy and shapely 2.
Pass the parent PCB, candidate PCB and an output JSON path, in that order.
"""

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pcbnew
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu
from shapely import LineString, Point, Polygon, contains_xy, union_all

NET = "D__5V_DIG"
PLANE = "In2.Cu"
COPPER_RESISTIVITY = 0.01724  # ohm mm²/m at 20 °C
SHEET_OHMS = COPPER_RESISTIVITY / (1000 * 0.018)
HEADERS = tuple(f"D_J{index}" for index in range(3002, 3006))


def polygon_set(poly):
    def points(chain):
        return [
            (p.x / 1e6, p.y / 1e6)
            for p in (chain.CPoint(i) for i in range(chain.PointCount()))
        ]

    return union_all(
        [
            Polygon(
                points(poly.COutline(i)),
                [points(poly.CHole(i, j)) for j in range(poly.HoleCount(i))],
            ).buffer(0)
            for i in range(poly.OutlineCount())
            if poly.COutline(i).PointCount() >= 3
        ]
    )


def geometry(board_path):
    board = pcbnew.LoadBoard(str(board_path))
    plane_id = board.GetLayerID(PLANE)
    shapes = [
        polygon_set(z.GetFilledPolysList(plane_id))
        for z in board.Zones()
        if z.GetNetname() == NET and z.IsOnLayer(plane_id) and not z.GetIsRuleArea()
    ]
    lands, drills, tracks, bores = {}, {}, {}, []
    terminals = {}
    items = list(board.GetTracks()) + [
        p for f in board.GetFootprints() for p in f.Pads()
    ]
    for item in items:
        if item.GetNetname() != NET:
            continue
        uid = item.m_Uuid.AsString()
        pos = tuple(v / 1e6 for v in item.GetPosition())
        for layer_id in board.GetEnabledLayers().CuStack():
            if not item.IsOnLayer(layer_id):
                continue
            layer = board.GetLayerName(layer_id)
            poly = pcbnew.SHAPE_POLY_SET()
            item.TransformShapeToPolygon(poly, layer_id, 0, 1000, pcbnew.ERROR_OUTSIDE)
            poly.Simplify()
            shape = polygon_set(poly)
            if layer == PLANE:
                shapes.append(shape)
            if isinstance(item, pcbnew.PAD):
                drill = max(item.GetDrillSize()) / 1e6
                terminals[
                    item.GetParentFootprint().GetReference(), item.GetNumber(), layer
                ] = uid
            elif isinstance(item, pcbnew.PCB_VIA):
                drill = item.GetDrillValue() / 1e6
            else:
                end = tuple(v / 1e6 for v in item.GetEnd())
                tracks.setdefault(layer, []).append((pos, end, item.GetWidth() / 1e6))
                continue
            if uid not in drills and drill > 0:
                bores.append(Point(pos).buffer(drill / 2))
            drills[uid] = drill
            lands[uid, layer] = shape
    return (
        union_all(shapes).difference(union_all(bores)),
        lands,
        drills,
        tracks,
        terminals,
    )


def solve(layout, pitch, options, add_plates, auxiliary_pitch):
    plane, lands, drills, tracks, terminals = layout
    x0, y0, x1, y1 = plane.bounds

    def centers(low, high):
        return (
            np.arange(math.floor(low / pitch), math.ceil(high / pitch)) + 0.5
        ) * pitch

    xs, ys = centers(x0, x1), centers(y0, y1)
    xx, yy = np.meshgrid(xs, ys)
    present = contains_xy(plane, xx, yy)
    grid = np.full(present.shape, -1)
    count = int(present.sum())
    grid[present] = np.arange(count)
    starts, ends, conductance = [], [], []
    for a, b in [(grid[:, :-1], grid[:, 1:]), (grid[:-1], grid[1:])]:
        joined = (a >= 0) & (b >= 0)
        starts.extend(a[joined])
        ends.extend(b[joined])
        conductance.extend(np.full(joined.sum(), 1 / SHEET_OHMS))

    nodes = {}

    def node(key):
        return nodes.setdefault(key, count + len(nodes))

    def connect(a, b, ohms):
        if a != b:
            starts.append(a)
            ends.append(b)
            conductance.append(1 / ohms)

    for (uid, layer), land in lands.items():
        k = node((uid, layer))
        drill = drills[uid]
        if layer != PLANE and drill > 0:
            barrel_ohms = COPPER_RESISTIVITY * 1.6 / (1000 * math.pi * drill * 0.020)
            connect(k, node((uid, PLANE)), barrel_ohms)
        elif layer == PLANE:
            a, b, c, d = land.bounds
            loc = np.ix_((ys >= b) & (ys <= d), (xs >= a) & (xs <= c))
            pixels = grid[loc][contains_xy(land, xx[loc], yy[loc])]
            contacts = pixels[pixels >= 0]
            assert len(contacts), uid
            for index in contacts:
                connect(k, int(index), 1e-6)

    for layer, pieces in tracks.items():
        if layer == PLANE:
            continue
        endpoints = {p for a, b, _ in pieces for p in (a, b)}

        def contact(point):
            for (uid, side), land in lands.items():
                if side == layer and land.distance(Point(point)) < 0.001:
                    return node((uid, layer))
            return node((point, layer))

        # Mesh the entire length of each track touching an auxiliary pour.
        # The parent meshes the same tracks with the candidate pour omitted.
        candidates = options.get(layer)
        distributed_tracks = set()
        if candidates is not None:
            pour_extent = union_all(candidates)
            for a, b, width in pieces:
                if pour_extent.intersects(LineString([a, b]).buffer(width / 2)):
                    distributed_tracks.add((a, b, width))
            field = union_all(
                [
                    *(candidates if add_plates else []),
                    *[
                        LineString([a, b]).buffer(width / 2)
                        for a, b, width in distributed_tracks
                    ],
                ]
            )
            # Include actual same-net drill annuli, without metallizing the bores.
            touching = [
                (uid, land)
                for (uid, side), land in lands.items()
                if side == layer and field.intersects(land)
            ]
            contact_lands = [land for uid, land in touching]
            holes = [
                land.centroid.buffer(drills[uid] / 2)
                for uid, land in touching
                if drills[uid] > 0
            ]
            field = union_all([field, *contact_lands]).difference(union_all(holes))
            x0, y0, x1, y1 = field.bounds
            sheet_columns = (
                np.arange(
                    math.floor(x0 / auxiliary_pitch), math.ceil(x1 / auxiliary_pitch)
                )
                + 0.5
            ) * auxiliary_pitch
            sheet_rows = (
                np.arange(
                    math.floor(y0 / auxiliary_pitch), math.ceil(y1 / auxiliary_pitch)
                )
                + 0.5
            ) * auxiliary_pitch
            sheet_x, sheet_y = np.meshgrid(sheet_columns, sheet_rows)
            live = contains_xy(field, sheet_x, sheet_y)
            sheet_nodes = np.full(live.shape, -1)
            sheet_positions = np.column_stack([sheet_x[live], sheet_y[live]])
            sheet_nodes[live] = [node(("sheet", layer, i)) for i in range(live.sum())]
            tree = cKDTree(sheet_positions)
            for x, y in [
                (sheet_nodes[:, :-1], sheet_nodes[:, 1:]),
                (sheet_nodes[:-1], sheet_nodes[1:]),
            ]:
                keep = (x >= 0) & (y >= 0)
                starts.extend(x[keep])
                ends.extend(y[keep])
                conductance.extend(np.full(keep.sum(), 1 / SHEET_OHMS))
            for uid, land in touching:
                inside_land = contains_xy(
                    land, sheet_positions[:, 0], sheet_positions[:, 1]
                )
                assert inside_land.any()
                for v in sheet_nodes[live][inside_land]:
                    connect(node((uid, layer)), v, 1e-6)
            join_points = {p for a, b, width in distributed_tracks for p in (a, b)} | {
                p
                for p in endpoints
                if any(
                    LineString([a, b]).distance(Point(p)) < 1e-5
                    for a, b, width in distributed_tracks
                )
            }
            vertices = sheet_nodes[live]
            for p in join_points:
                if any(land.distance(Point(p)) < 0.001 for uid, land in touching):
                    continue
                dist, i = tree.query(p)
                assert dist < auxiliary_pitch * 1.5, (dist, p)
                connect(contact(p), vertices[i], 1e-6)
        for a, b, width in pieces:
            if (a, b, width) in distributed_tracks:
                continue
            line = LineString([a, b])
            joints = sorted(
                (line.project(Point(p)), p)
                for p in endpoints
                if line.distance(Point(p)) < 0.00001
            )
            for (s, p), (t, q) in zip(joints, joints[1:]):
                if t > s:
                    connect(contact(p), contact(q), SHEET_OHMS * (t - s) / width)

    size = count + len(nodes)
    u, v, g = map(np.asarray, (starts, ends, conductance))
    matrix = coo_matrix(
        (np.r_[g, g, -g, -g], (np.r_[u, v, u, v], np.r_[u, v, v, u])),
        shape=(size, size),
    ).tocsr()
    source = nodes[terminals["D_J1001", "1", "F.Cu"], "F.Cu"]
    sinks = [
        nodes[terminals[r, pin, "F.Cu"], "F.Cu"]
        for r in HEADERS
        for pin in ("25", "26")
    ]
    # Each column is a 1-A basis load. The last shares 1 A among four drivers.
    driver_nodes = [
        nodes[terminals[r, "32", "F.Cu"], "F.Cu"]
        for r in ("D_U3001", "D_U3002", "D_U3003", "D_U3004")
    ]
    _, labels = connected_components(matrix, directed=False)
    assert all(labels[t] == labels[source] for t in sinks)
    free = np.flatnonzero((labels == labels[source]) & (np.arange(size) != source))
    loads = np.zeros((size, 4))
    for i, sink in enumerate(sinks):
        loads[sink, i // 2] = 0.5
    assert all(labels[t] == labels[source] for t in driver_nodes)
    loads = np.column_stack([loads, np.zeros(size)])
    loads[driver_nodes, 4] = 0.25
    voltage = np.zeros_like(loads)
    voltage[free] = splu(matrix[free][:, free].tocsc()).solve(loads[free])
    residual = np.abs(matrix @ voltage - loads)
    assert residual[free].max() < 1e-6 and np.abs(residual[source] - 1).max() < 1e-6
    transfer = voltage[sinks].reshape((4, 2, 5)).mean(axis=1)
    allocation = np.array([96.0, 96.0, 96.0, 96.0, 360.0])
    return dict(
        step_mm=pitch,
        active_nodes=len(free),
        max_KCL_residual_A=float(residual[free].max()),
        header_transfer_ohm=transfer.tolist(),
        four_96mA_drop_mV=(transfer[:, :4] @ np.full(4, 96.0)).tolist(),
        headers_with_drivers_mV=(transfer @ allocation).tolist(),
        driver_logic_VCC_drop_mV=(voltage[driver_nodes] @ allocation).tolist(),
    )


if __name__ == "__main__":
    parent, candidate, output = map(Path, sys.argv[1:4])
    target = pcbnew.LoadBoard(str(candidate))
    options = {}
    for zone in target.Zones():
        if zone.GetIsRuleArea() or zone.GetNetname() != NET:
            continue
        for layer in target.GetEnabledLayers().CuStack():
            name = target.GetLayerName(layer)
            if name == PLANE or not zone.IsOnLayer(layer):
                continue
            shape = polygon_set(zone.GetFilledPolysList(layer))
            if not shape.is_empty:
                options.setdefault(name, []).append(shape)
    assert set(options) == {"B.Cu", "In3.Cu", "F.Cu"}
    results = dict(
        assumptions="18 µm copper at 20°C, 20 µm plating, full 1.6 mm barrels. Four 96 mA headers plus 90 mA for each of four LED drivers, fed at D_J1001 pin 1. Excludes connectors, harness, other system loads and temperature rise.",
        order=HEADERS,
        auxiliary_fill_area_mm2={k: union_all(v).area for k, v in options.items()},
    )
    for label, path, plates in [
        ("parent", parent, False),
        ("candidate", candidate, True),
    ]:
        results[label + "_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        grid = geometry(path)
        rows = []
        for pitch, auxiliary_pitch in ((0.20, 0.12), (0.15, 0.08)):
            row = solve(grid, pitch, options, plates, auxiliary_pitch)
            row["auxiliary_pitch_mm"] = auxiliary_pitch
            rows.append(row)
            print(label, pitch, auxiliary_pitch, row["four_96mA_drop_mV"], flush=True)
        results[label] = rows
        output.write_text(json.dumps(results, indent=2) + "\n")
