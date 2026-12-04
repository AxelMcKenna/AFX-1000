"""Place the displaced fan supply, relay and bleed near their original lands."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path

import pcbnew
from shapely import Point, Polygon, STRtree, box, union_all
from shapely.affinity import scale, translate

from screen_floorplan import BOARD, CAPTURE, shape, xy
from screen_support import orient


def screen(profile, wide=False, support=None):
    config = json.loads(profile.read_text())
    layout = config["pair_screen"]["paired_regulator_and_switches_at_load"]
    seed = config["pair_screen"]["load_takeoff"]["fewest_local_body_conflicts"][0]
    displaced = set(layout["additional_bodies_to_relocate"] + layout["switch_bodies_to_relocate"])
    clusters = [("F_U2", "F_C1", "F_C6"), ("F_U15",), ("E_R8",)]
    radius, pitch = (32, 1.0) if wide else (12, 0.5)
    if wide:
        clusters = [("F_U2",), ("F_U15",), ("F_C1",), ("F_C6",), ("E_R8",)]
    if set(itertools.chain.from_iterable(clusters)) != displaced or config["switch_mounting_face"] != "F.Cu":
        raise ValueError("This screen is for the front-side takeoff-first cluster")
    pcb = pcbnew.LoadBoard(str(BOARD))
    fps = {f.GetReference(): f for f in pcb.GetFootprints()}
    cap = json.loads(CAPTURE.read_text())
    board = next(b for b in cap["boards"] if b["id"] == "power")
    bounds = (
        Polygon(board["outline"])
        .buffer(-0.5)
        .difference(union_all([Point(x, y).buffer(d / 2 + 0.5) for x, y, d in board["holes"]]))
    )
    env = {n: (box(*r), z) for n, r, z in cap["component_envelopes"]}
    others = [(n, g, z) for n, (g, z) in env.items() if n not in displaced | {"P_U7", "E_Q1", "E_Q2"}]
    others += [(name, box(*r), z) for name, r, z in cap["rear_body_envelopes"] + cap["tail_envelopes"]]
    others += [(x["id"], box(*x["xy"]), x["z"]) for x in cap["context"] if "xy" in x and "z" in x]
    moved = {
        "P_U7": (layout["regulator_center_mm"], layout["regulator_rotation_deg"]),
        "E_Q1": (layout["q1_center_mm"], seed["additional_pair_rotation_deg"] + 90),
        "E_Q2": (layout["q2_center_mm"], seed["additional_pair_rotation_deg"] + 90),
    }

    def body(n):
        return union_all([env[n][0], shape(fps[n].GetCourtyard(pcbnew.F_CrtYd))])

    added = [orient(body(n), xy(fps[n]), rot, at) for n, (at, rot) in moved.items()]
    win = box(5, 118, 90, 205)
    front = pcbnew.F_Cu
    obstacles = {face: [] for face in (pcbnew.F_Cu, pcbnew.B_Cu)}
    masks = {n: [] for n in displaced}
    for item in [*pcb.GetTracks(), *[p for f in fps.values() for p in f.Pads()]]:
        ref = item.GetParentFootprint().GetReference() if item.GetClass() == "PAD" else None
        bb = item.GetBoundingBox()
        if not win.intersects(
            box(bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6)
        ):
            continue
        for face in obstacles:
            if not item.IsOnLayer(face):
                continue
            native = pcbnew.SHAPE_POLY_SET()
            item.TransformShapeToPolygon(native, face, 0, 1000, pcbnew.ERROR_OUTSIDE)
            geom = shape(native)
            if ref in displaced and face == front:
                masks[ref].append((item.GetNetname(), geom))
            elif ref not in displaced | set(moved):
                obstacles[face].append((item.GetNetname(), item.GetClass(), item.m_Uuid.AsString(), geom))
    trees = {face: STRtree([r[-1] for r in obs]) for face, obs in obstacles.items()}
    back_added = []
    if support:
        passive_plan = json.loads(support.read_text())
        for n, site in passive_plan["selected"].items():
            outline = union_all([env[n][0], shape(fps[n].GetCourtyard(pcbnew.B_CrtYd))])
            back_added.append(orient(outline, xy(fps[n]), site["additional_rotation_deg"], site["center_mm"]))
        back_added.append(box(*passive_plan["backside_reserve_bounds_mm"]))
    candidates = []
    for cluster in clusters:
        origin = xy(fps[cluster[0]])
        flip = bool(support and cluster == ("F_U15",))
        face = pcbnew.B_Cu if flip else pcbnew.F_Cu
        ob = obstacles[face]
        tree = trees[face]
        mirror_z = 2 * board["z"] + board["thickness"]
        # Native Z ranges vary across the F_U2 bypass group.
        fixed = {}
        for n in cluster:
            lo, hi = env[n][1]
            if flip:
                lo, hi = mirror_z - hi, mirror_z - lo
            shapes = [g for _, g, (z0, z1) in others if min(hi, z1) > max(lo, z0) and g.intersects(win)]
            for ref, f in fps.items():
                if ref not in displaced | set(moved) and Point(xy(f)).distance(win) < 12:
                    court = shape(f.GetCourtyard(pcbnew.B_CrtYd if flip else pcbnew.F_CrtYd))
                    if not court.is_empty:
                        shapes.append(court)
            fixed[n] = union_all(shapes + (back_added if flip else added)).buffer(0.2)
        options = []
        for ang in (0, 90, 180, 270):
            geom = {n: orient(body(n), origin, ang, (0, 0)) for n in cluster}
            layers = [(net, orient(p, origin, ang, (0, 0))) for n in cluster for net, p in masks[n]]
            if flip:
                geom = {n: scale(g, xfact=-1, origin=(0, 0)) for n, g in geom.items()}
                layers = [(net, scale(g, xfact=-1, origin=(0, 0))) for net, g in layers]
            for dx, dy in itertools.product(range(-int(radius / pitch), int(radius / pitch) + 1), repeat=2):
                x, y = origin[0] + dx * pitch, origin[1] + dy * pitch
                # The entire rigid group moves together.
                placed = {n: translate(g, x, y) for n, g in geom.items()}
                if any(not bounds.covers(g) or fixed[n].intersects(g) for n, g in placed.items()):
                    continue
                hits = set()
                for net, g in layers:
                    here = translate(g, x, y)
                    hits.update(
                        ob[j][2]
                        for j in tree.query(here, predicate="dwithin", distance=0.20)
                        if ob[j][0] != net
                    )
                options.append(
                    (
                        len(hits),
                        Point(x, y).distance(Point(origin)),
                        Point(x, y),
                        ang,
                        union_all(list(placed.values())),
                        sorted(hits),
                    )
                )
        candidates.append(sorted(options, key=lambda q: q[:2])[:240])
    partial = [(0.0, 0.0, [], {})]
    for group, opts in zip(clusters, candidates):
        forward = []
        for hits, delta, already, selection in partial:
            found = 0
            for count, move, center, angle, outline, touched in opts:
                flip = bool(support and group == ("F_U15",))
                if any(other_face == flip and outline.distance(g) < 0.20 for other_face, g in already):
                    continue
                selected = {
                    **selection,
                    group[0]: dict(
                        mount_face="B.Cu" if flip else "F.Cu",
                        rigid_members=group,
                        center_mm=list(center.coords[0]),
                        rotation_deg=angle,
                        displacement_mm=move,
                        copper_uuids_to_reroute=touched,
                    ),
                }
                forward.append((hits + count, delta + move, already + [(flip, outline)], selected))
                found += 1
                if found == 30:
                    break
        partial = sorted(forward, key=lambda x: x[:2])[:64]
    return dict(
        board_sha256=hashlib.sha256(BOARD.read_bytes()).hexdigest(),
        profile=profile.name,
        backside_relay=bool(support),
        search_radius_per_axis_mm=radius,
        grid_mm=pitch,
        candidate_counts_capped_at_240=[len(v) for v in candidates],
        selected=partial[0][-1] if partial else None,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("profile", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--wide", action="store_true", help="Fit individually on a wider 32 mm grid window")
    p.add_argument(
        "--back-relay",
        type=Path,
        help="Try the relay on the back, protecting the new regulator support placement",
    )
    a = p.parse_args()
    a.output.write_text(json.dumps(screen(a.profile, a.wide, a.back_relay), indent=2) + "\n")
