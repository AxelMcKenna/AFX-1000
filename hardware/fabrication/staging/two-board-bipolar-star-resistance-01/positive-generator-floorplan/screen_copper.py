"""Estimate optimistic DC bounds for the fixed-interface joint placements."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pcbnew
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from shapely import (
    LineString,
    MultiPoint,
    Point,
    Polygon,
    box,
    contains_xy,
    get_parts,
    union_all,
    voronoi_polygons,
)
from shapely.affinity import rotate, scale, translate

from hardware.fabrication.capture_partial_board import polygons


LAYERS = ("F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "In5.Cu", "In6.Cu", "B.Cu")
NAMES = ("PWR_P19_SRC", "/E_rail_disconnect/P19_COMMON", "PWR_P19")
BASE = Path(__file__).resolve().parents[2] / "two-board-clamp-input-bypass-640"
RHO = 0.01724 * (1 + 0.00393 * (85 - 20))


def poly(native):
    return union_all([Polygon(p["outer"], p["holes"]).buffer(0) for p in polygons(native)])


def positioned(native, at, dest, angle, flip=False):
    item = translate(native, -at.x / 1e6, -at.y / 1e6)
    if flip:
        item = scale(item, xfact=-1, origin=(0, 0))
    return translate(rotate(item, angle, origin=(0, 0)), *dest)


def field(board):
    obs = {l: [] for l in LAYERS}
    small = box(39, 111, 101, 182.5)
    for t in [*board.GetTracks(), *[p for f in board.GetFootprints() for p in f.Pads()]]:
        bounds = t.GetBoundingBox()
        if not small.intersects(
            box(
                bounds.GetLeft() / 1e6,
                bounds.GetTop() / 1e6,
                bounds.GetRight() / 1e6,
                bounds.GetBottom() / 1e6,
            )
        ):
            continue
        ref = t.GetParentFootprint().GetReference() if t.GetClass() == "PAD" else None
        for l in LAYERS:
            layer = board.GetLayerID(l)
            if t.IsOnLayer(layer):
                outline = pcbnew.SHAPE_POLY_SET()
                t.TransformShapeToPolygon(outline, layer, 0, 1000, pcbnew.ERROR_OUTSIDE)
                obs[l].append((t.GetNetname(), t.GetClass(), ref, poly(outline), t.m_Uuid.AsString()))
    zones = {l: {} for l in LAYERS}
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for l in LAYERS:
            layer = board.GetLayerID(l)
            if z.IsOnLayer(layer):
                g = poly(z.GetFilledPolysList(layer)).intersection(small)
                if not g.is_empty:
                    zones[l].setdefault(z.GetNetname(), []).append(g)
    return obs, {l: {n: union_all(gs) for n, gs in nets.items()} for l, nets in zones.items()}


def solve(shapes, terminal1, terminal2, pitch):
    # Perfect local layer transfers give an optimistic bound even where no hole fits.
    g = union_all(shapes)
    left, top, right, bottom = g.bounds
    xx, yy = np.meshgrid(np.arange(left + pitch / 2, right, pitch), np.arange(top + pitch / 2, bottom, pitch))
    layers = [contains_xy(m, xx, yy) for m in shapes]
    use = np.logical_or.reduce(layers)
    index = np.full(use.shape, -1, int)
    index[use] = np.arange(use.sum())
    ends = []
    for ls in [terminal1, terminal2]:
        mask = np.logical_or.reduce([contains_xy(p, xx, yy) for p in ls])
        cells = index[use & mask]
        if not len(cells):
            return None
        ends.append(cells)
    for cells in ends:
        index[np.isin(index, cells)] = cells[0]
    i = []
    j = []
    weight = []
    for dy, dx in [(1, 0), (0, 1)]:
        first = (slice(dy, None), slice(dx, None))
        second = (slice(None, -dy or None), slice(None, -dx or None))
        pairs = np.sum([a[first] & a[second] for a in layers], axis=0)
        count = pairs > 0
        i.extend(index[first][count])
        j.extend(index[second][count])
        weight.extend(pairs[count] * (0.070 / RHO))
    i, j, w = map(np.array, (i, j, weight))
    n = int(use.sum())
    mat = coo_matrix((np.r_[w, w, -w, -w], (np.r_[i, j, i, j], np.r_[i, j, j, i])), shape=(n, n)).tocsr()
    _, groups = connected_components(mat, directed=False)
    start, end = [c[0] for c in ends]
    if groups[start] != groups[end]:
        return None
    keep = np.flatnonzero((groups == groups[start]) & (np.arange(n) != end))
    at = np.searchsorted(keep, start)
    injection = np.zeros(len(keep))
    injection[at] = 1.0
    return float(spsolve(mat[keep][:, keep], injection)[at])


def ownership(lines):
    seeds = []
    for line in lines:
        seeds.extend(line.interpolate(t) for t in np.linspace(0, line.length, int(line.length / 0.5) + 2))
    regions = [[] for _ in lines]
    for cell in get_parts(voronoi_polygons(MultiPoint(seeds), extend_to=box(35, 100, 111, 185))):
        inner = cell.representative_point()
        group = min(range(len(lines)), key=lambda i: inner.distance(lines[i]))
        regions[group].append(cell)
    return [union_all(group).buffer(-0.10) for group in regions]


def finite(shapes, ends, faces, sites, header, pitch):
    path = Path(__file__).resolve().parents[1] / "verify_star.py"
    spec = importlib.util.spec_from_file_location("verify_star", path)
    util = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(util)
    barrels = {}
    annulus = []
    for i, (pt, drill, radius) in enumerate(sites):
        land = pt.buffer(radius, quad_segs=12)
        annulus.append(land)
        barrels[str(i)] = (pt, drill, {l: land for l in LAYERS})
    if header:
        land = ends[1][0]
        barrels["header"] = (land.centroid, 1.0, {l: land for l in LAYERS})
        annulus.append(land)
    holes = union_all([pt.buffer(diameter / 2, quad_segs=12) for pt, diameter, _ in barrels.values()])
    combined = union_all(annulus)
    copper = {l: union_all([g, combined]).difference(holes) for l, g in zip(LAYERS, shapes)}
    labels = ("source", "sink")
    terms = {k: [(face, p) for p in lands] for k, lands, face in zip(labels, ends, faces)}
    bounds = union_all(list(copper.values())).bounds
    try:
        return util.measure_mesh(bounds, copper, barrels, terms, *labels, pitch)[-1]["resistance_mohm"]
    except ValueError as exc:
        return str(exc)


def examine(board, obs, zones, profile, clear_bridge=False, support=None, artwork=None, fine=False):
    config = json.loads(profile.read_text())
    layout = config["pair_screen"]["paired_regulator_and_switches_at_load"]
    seed = config["pair_screen"]["load_takeoff"]["fewest_local_body_conflicts"][0]
    back = config.get("switch_mounting_face", "F.Cu") == "B.Cu"
    omit = {
        "E_Q1",
        "E_Q2",
        "P_U7",
        "P_C35",
        "P_C37",
        *layout["switch_bodies_to_relocate"],
        *layout["additional_bodies_to_relocate"],
    }
    disrupted = set(
        seed.get("switch_face_copper_items_within_0p2_mm", seed.get("front_copper_items_within_0p2_mm", []))
    )
    f = {p.GetReference(): p for p in board.GetFootprints()}
    face = "B.Cu" if back else "F.Cu"
    move = {}
    for n, coord in [("E_Q1", layout["q1_center_mm"]), ("E_Q2", layout["q2_center_mm"])]:
        move[n] = (coord, seed["additional_pair_rotation_deg"] + (-90 if back else 90), back)
    front = f["P_U7"].GetPosition()
    for n in ["P_U7", "P_C35", "P_C37"]:
        x = f[n].GetPosition()
        off = rotate(
            Point((x.x - front.x) / 1e6, (x.y - front.y) / 1e6),
            layout["regulator_rotation_deg"],
            origin=(0, 0),
        )
        center = layout["regulator_center_mm"]
        move[n] = ([center[0] + off.x, center[1] + off.y], layout["regulator_rotation_deg"], False)
    thermal = positioned(
        box(front.x / 1e6 - 4, front.y / 1e6 - 3, front.x / 1e6 + 4, front.y / 1e6 + 3),
        front,
        *move["P_U7"][:2],
    )
    if support:
        support_plan = json.loads(support.read_text())
        if support_plan["source_floorplan"] != profile.name:
            raise ValueError("Support positions belong to another floorplan")
        for ref, site in support_plan["selected"].items():
            move[ref] = (site["center_mm"], site["additional_rotation_deg"], False)
            omit.add(ref)
    pads = {}
    lands = {l: [] for l in LAYERS}
    for r in [*move, "E_J3"]:
        for p in f[r].Pads():
            n = p.GetNetname()
            l = "B.Cu" if f[r].IsFlipped() else "F.Cu"
            if not p.IsOnLayer(board.GetLayerID(l)):
                continue
            nat = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(nat, board.GetLayerID(l), 0, 1000, pcbnew.ERROR_OUTSIDE)
            s = poly(nat)
            if r in move:
                dest, rot, flip = move[r]
                s = positioned(s, f[r].GetPosition(), dest, rot, flip)
                if flip:
                    l = face
                lands[l].append((n, s))
            pads.setdefault((r, p.GetNumber()), []).append(s)
    legs = [
        ([p for pin in ("1", "2", "3", "9") for p in pads["P_U7", pin]], pads["E_Q1", "3"]),
        (pads["E_Q1", "1"], pads["E_Q2", "1"]),
        (pads["E_Q2", "3"], pads["E_J3", "1"]),
    ]
    bridge = union_all([*legs[1][0], *legs[1][1]]).convex_hull
    if clear_bridge:
        for net, kind, ref, geometry, uid in obs[face]:
            if kind in ("PCB_TRACK", "PCB_VIA") and net != NAMES[1] and geometry.distance(bridge) < 0.21:
                disrupted.add(uid)
    obstacles = {l: {} for l in LAYERS}
    refs = {}
    for idx, l in enumerate(LAYERS):
        projected = union_all(
            [
                p.buffer(0.5)
                for k in (idx - 1, idx + 1)
                if 0 <= k < 8
                for n, kind, ref, p, _ in obs[LAYERS[k]]
                if kind == "PCB_TRACK" and n != "PWR_AGND"
            ]
        )
        refs[l] = zones[l].get("PWR_AGND", Polygon()).intersection(projected)
        for net in NAMES:
            ob = [p for n, p in zones[l].items() if n not in (net, "PWR_AGND")]
            ob += [
                p for n, kind, ref, p, uid in obs[l] if n != net and ref not in omit and uid not in disrupted
            ]
            ob += [p for n, p in lands[l] if n != net]
            obstacles[l][net] = union_all(ob).buffer(0.2)
    lines = [LineString([union_all(t).centroid for t in (one, two)]) for one, two in legs]
    allocated = ownership(lines)
    stage = []
    layout_art = []
    for idx, (n, (one, two)) in enumerate(zip(NAMES, legs)):
        points = [union_all(t).centroid for t in (one, two)]
        corridor = LineString(points).buffer(9, quad_segs=8).intersection(box(39, 111, 101, 182))
        shapes = [corridor.difference(union_all([obstacles[l][n], refs[l]])) for l in LAYERS]
        rows = [dict(mesh_mm=p, resistance_mohm=solve(shapes, one, two, p)) for p in (0.2, 0.125)]
        plates = []
        for l, g in zip(LAYERS, shapes):
            if idx == 1 and l == face:
                plate = g.intersection(union_all([allocated[idx], bridge]))
            elif idx != 1 and l == face:
                plate = g.intersection(allocated[idx]).difference(bridge.buffer(0.20))
            else:
                plate = g.intersection(allocated[idx])
            if l in ("In1.Cu", "In6.Cu"):
                plate = Polygon()
            if support and l == "B.Cu":
                if idx == 0:
                    plate = union_all([plate, thermal.difference(union_all([obstacles[l][n], refs[l]]))])
                else:
                    plate = plate.difference(thermal.buffer(0.20))
            plates.append(plate)
        # Keep each mounting-face land and its own same-net land tree.
        faces = ("F.Cu", face) if idx == 0 else ((face, face) if idx == 1 else (face, "F.Cu"))
        for lands_here, side in zip((one, two), faces):
            plates[LAYERS.index(side)] = union_all([plates[LAYERS.index(side)], *lands_here])
        foreign = [
            p
            for l in LAYERS
            for net, kind, ref, p, uid in obs[l]
            if net != n and ref not in omit and uid not in disrupted
        ]
        opens = [
            p
            for l in ("F.Cu", "B.Cu")
            for net, kind, ref, p, _ in obs[l]
            if kind == "PAD" and ref not in omit
        ]
        opens.extend(p for l in ("F.Cu", "B.Cu") for _, p in lands[l])
        blocked = union_all(
            [
                union_all(foreign).buffer(0.5),
                union_all(opens).buffer(0.45),
                union_all(list(refs.values())).buffer(0.5),
            ]
        )
        left, top, right, bottom = corridor.bounds
        candidates = []
        for x in np.arange(np.ceil(left * 2) / 2, right, 0.5):
            for y in np.arange(np.ceil(top * 2) / 2, bottom, 0.5):
                point = Point(x, y)
                if blocked.intersects(point) or not allocated[idx].covers(point.buffer(0.30)):
                    continue
                if sum(g.covers(point.buffer(0.12)) for g in plates) >= 2:
                    candidates.append((point, 0.30, 0.30))

        # Limit transfers near the two terminal stations. Locations outside the
        # stations are ordered by distance to the corridor centerline.
        def score(site):
            pt = site[0]
            return min(pt.distance(points[0]), pt.distance(points[1])) + 0.2 * pt.distance(lines[idx])

        sites = []
        for site in sorted(candidates, key=score):
            if all(site[0].distance(v[0]) >= 0.8 for v in sites):
                sites.append(site)
            if len(sites) >= 20:
                break
        if artwork:
            from shapely.geometry import mapping

            layout_art.append(
                dict(
                    net=n,
                    face=face,
                    plates={l: mapping(g) for l, g in zip(LAYERS, plates) if not g.is_empty},
                    via_sites=[list(i[0].coords[0]) for i in sites],
                    terminals=[[mapping(g) for g in pin] for pin in (one, two)],
                )
            )
        pitches = (0.15, 0.10, 0.075) if fine else (0.15,)
        finite_rows = [
            dict(mesh_mm=p, resistance_mohm=finite(plates, (one, two), faces, sites, idx == 2, p))
            for p in pitches
        ]
        stage.append(
            dict(
                net=n,
                two_land_center_distance_mm=points[0].distance(points[1]),
                rows=rows,
                finite_barrels=finite_rows,
                via_sites_mm=[list(z[0].coords[0]) for z in sites],
            )
        )
    thermal = positioned(
        box(front.x / 1e6 - 4, front.y / 1e6 - 3, front.x / 1e6 + 4, front.y / 1e6 + 3),
        front,
        *move["P_U7"][:2],
    )
    thermal_intruders = sorted(
        {
            (ref or kind, n)
            for n, kind, ref, p, _ in obs["B.Cu"]
            if ref not in omit and n != "PWR_P19_SRC" and p.intersects(thermal)
        }
    )
    local_intruders = [
        dict(net=n, area_mm2=geom.intersection(thermal).area)
        for n, geom in lands["B.Cu"]
        if n != "PWR_P19_SRC" and geom.intersection(thermal).area > 1e-6
    ]
    if artwork:
        artwork.write_text(
            json.dumps(dict(disrupted=sorted(disrupted), moves=move, layout=layout_art)) + "\n"
        )
    return dict(
        profile=profile.name,
        support_profile=support.name if support else None,
        clear_source_bridge=clear_bridge,
        legs=stage,
        known_copper_items_to_reroute=sorted(disrupted),
        moved_foreign_lands_inside_thermal_reserve=local_intruders,
        thermal_reserve_xy_bounds_mm=thermal.bounds,
        thermal_reserve_area_mm2=thermal.area,
        copper_objects_in_thermal_reserve=thermal_intruders,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("profiles", nargs="+", type=Path)
    p.add_argument(
        "--clear-bridge",
        action="store_true",
        help="Reserve the direct source bridge and report crossing tracks and vias for relocation",
    )
    p.add_argument(
        "--support",
        type=Path,
        help="Use local regulator passives and an 8 × 6 mm backside heat-spreading area",
    )
    p.add_argument(
        "--artwork", type=Path, help="Export plate outlines, transfers, displaced objects and terminals"
    )
    p.add_argument("--fine", action="store_true", help="Add two finer meshes for each copper path")
    args = p.parse_args()
    src = BASE / "power_protection.kicad_pcb"
    b = pcbnew.LoadBoard(str(src))
    obs, z = field(b)
    rows = []
    for profile in args.profiles:
        rows.append(examine(b, obs, z, profile, args.clear_bridge, args.support, args.artwork, args.fine))
        args.output.write_text(
            json.dumps(
                dict(board_sha256=hashlib.sha256(src.read_bytes()).hexdigest(), alternatives=rows), indent=2
            )
            + "\n"
        )
