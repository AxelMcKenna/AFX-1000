"""Fit the LT3080 passives around its reserved backside heat-spreading copper."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path

import pcbnew
from shapely import Point, Polygon, box, union_all
from shapely.affinity import rotate, translate

from screen_floorplan import BOARD, CAPTURE, shape, xy


def orient(geom, origin, angle, target):
    local = translate(geom, -origin[0], -origin[1])
    return translate(rotate(local, angle, origin=(0, 0)), *target)


def fit(profile):
    design = json.loads(profile.read_text())
    plan = design["pair_screen"]["paired_regulator_and_switches_at_load"]
    origin = plan["regulator_center_mm"]
    angle = plan["regulator_rotation_deg"]
    capture = json.loads(CAPTURE.read_text())
    board = next(b for b in capture["boards"] if b["id"] == "power")
    boundary = (
        Polygon(board["outline"])
        .buffer(-0.5)
        .difference(union_all([Point(x, y).buffer(d / 2 + 0.5) for x, y, d in board["holes"]]))
    )
    native = pcbnew.LoadBoard(str(BOARD))
    footprints = {f.GetReference(): f for f in native.GetFootprints()}
    envelopes = {ref: (box(*bounds), z) for ref, bounds, z in capture["component_envelopes"]}
    regulator = footprints["P_U7"]
    reserve = translate(rotate(box(-4, -3, 4, 3), angle, origin=(0, 0)), *origin)
    pins = {
        pad.GetNumber(): orient(Point(xy(pad)), xy(regulator), angle, origin)
        for pad in regulator.Pads()
        if pad.GetNumber()
    }
    targets = {
        "P_C36": ("5", "1"),
        "P_C37": ("9", "1"),
        "P_C35": ("4", "1"),
        "P_R23": ("4", "2"),
        "P_C38": ("9", "1"),
    }
    mobile = (
        set(targets)
        | {"E_Q1", "E_Q2", "P_U7"}
        | set(plan["additional_bodies_to_relocate"])
        | set(plan["switch_bodies_to_relocate"])
    )
    bodies = [
        (tag, box(*bounds), z)
        for tag, bounds, z in capture["rear_body_envelopes"] + capture["tail_envelopes"]
    ]
    bodies += [(x["id"], box(*x["xy"]), x["z"]) for x in capture["context"] if "xy" in x and "z" in x]
    fixed = [(n, g, z) for n, (g, z) in envelopes.items() if n not in mobile] + bodies
    scope = reserve.buffer(15).envelope
    back_copper = []
    for item in [*native.GetTracks(), *[p for f in footprints.values() for p in f.Pads()]]:
        if not item.IsOnLayer(pcbnew.B_Cu):
            continue
        ref = item.GetParentFootprint().GetReference() if item.GetClass() == "PAD" else None
        bounds = item.GetBoundingBox()
        if ref in mobile or not scope.intersects(
            box(
                bounds.GetLeft() / 1e6,
                bounds.GetTop() / 1e6,
                bounds.GetRight() / 1e6,
                bounds.GetBottom() / 1e6,
            )
        ):
            continue
        ps = pcbnew.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(ps, pcbnew.B_Cu, 0, 1000, pcbnew.ERROR_OUTSIDE)
        back_copper.append((item.GetNetname(), shape(ps)))
    options = {}
    for name, (pin, terminal) in targets.items():
        part = footprints[name]
        body, z = envelopes[name]
        fixed_shapes = [
            g for _, g, span in fixed if min(z[1], span[1]) > max(z[0], span[0]) and g.intersects(scope)
        ]
        for ref, f in footprints.items():
            if ref in mobile or Point(xy(f)).distance(scope) > 10:
                continue
            court = shape(f.GetCourtyard(pcbnew.B_CrtYd))
            if not court.is_empty:
                fixed_shapes.append(court)
        obstruct = union_all(fixed_shapes).buffer(0.20)
        land = []
        for pad in part.Pads():
            if not pad.IsOnLayer(pcbnew.B_Cu):
                continue
            ps = pcbnew.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(ps, pcbnew.B_Cu, 0, 1000, pcbnew.ERROR_OUTSIDE)
            net = pad.GetNetname()
            obstacles = [g for n, g in back_copper if n != net]
            if net != "PWR_P19_SRC":
                obstacles.append(reserve)
            land.append((pad.GetNumber(), net, shape(ps), union_all(obstacles).buffer(0.20)))
        options[name] = []
        body = union_all([body, shape(part.GetCourtyard(pcbnew.B_CrtYd))])
        for rot in (0, 90, 180, 270):
            template = orient(body, xy(part), rot, (0, 0))
            land_offsets = [(i, n, orient(g, xy(part), rot, (0, 0)), obs) for i, n, g, obs in land]
            for dx, dy in itertools.product(range(-16, 17), repeat=2):
                cx, cy = origin[0] + dx * 0.5, origin[1] + dy * 0.5
                here = translate(template, cx, cy)
                if not boundary.covers(here) or obstruct.intersects(here):
                    continue
                shifted = [(i, n, translate(g, cx, cy), obs) for i, n, g, obs in land_offsets]
                if any(g.intersects(obs) for _, _, g, obs in shifted):
                    continue
                gap = next(g.centroid.distance(pins[pin]) for i, _, g, _ in shifted if i == terminal)
                options[name].append(
                    (
                        gap,
                        here,
                        dict(
                            center_mm=[cx, cy],
                            additional_rotation_deg=rot,
                            target_pin="P_U7:" + pin,
                            target_land_center_distance_mm=gap,
                        ),
                    )
                )
        options[name].sort(key=lambda row: row[0])
    best = None
    # Keep a set of partial solutions so the first tight site does not consume
    # the only viable position for another bypass or set resistor.
    partial = [(0.0, [], {})]
    for name in sorted(targets, key=lambda n: len(options[n])):
        future = []
        for cost, placed, choice in partial:
            count = 0
            for gap, g, report in options[name]:
                if any(g.distance(other) < 0.20 for other in placed):
                    continue
                future.append((cost + gap, placed + [g], {**choice, name: report}))
                count += 1
                if count >= 24:
                    break
        partial = sorted(future, key=lambda group: group[0])[:64]
        if not partial:
            break
    if partial:
        best = partial[0][2]
    return dict(
        board_sha256=hashlib.sha256(BOARD.read_bytes()).hexdigest(),
        source_floorplan=profile.name,
        regulator_xy_mm=origin,
        backside_reserve_bounds_mm=reserve.bounds,
        grid_mm=0.5,
        candidate_counts={n: len(v) for n, v in options.items()},
        selected=best,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(fit(args.profile), indent=2) + "\n")
