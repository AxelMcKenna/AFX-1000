"""Check native moved pads, courtyards and captured chassis clearances."""

import argparse
import hashlib
import json
from pathlib import Path

import pcbnew
from shapely import Point, Polygon, box, union_all
from shapely.affinity import scale, translate

from screen_floorplan import BOARD, CAPTURE, shape, xy
from screen_support import orient


def verify(candidate, setup):
    moves = json.loads(setup.read_text())["moves"]
    old = pcbnew.LoadBoard(str(BOARD))
    new = pcbnew.LoadBoard(str(candidate))
    parents = {part.GetReference(): part for part in old.GetFootprints()}
    parts = {part.GetReference(): part for part in new.GetFootprints()}
    cap = json.loads(CAPTURE.read_text())
    power = next(b for b in cap["boards"] if b["id"] == "power")
    outline = Polygon(power["outline"])
    holes = union_all([Point(x, y).buffer(d / 2) for x, y, d in power["holes"]])
    edge = outline.difference(holes)
    mirror_z = 2 * power["z"] + power["thickness"]
    bodies = {tag: (box(*bounds), span) for tag, bounds, span in cap["component_envelopes"]}
    for tag, bounds, span in cap["rear_body_envelopes"] + cap["tail_envelopes"]:
        bodies["fixed " + tag] = (box(*bounds), span)
    for item in cap["context"]:
        if "xy" in item and "z" in item:
            bodies["context " + item["id"]] = (box(*item["xy"]), item["z"])

    def moved(ref, geom):
        at, angle, flip = moves[ref]
        local = orient(geom, xy(parents[ref]), angle, (0, 0))
        if flip:
            local = scale(local, xfact=-1, origin=(0, 0))
        return translate(local, *at)

    errors = []
    max_pad_error = 0.0
    for ref, (at, angle, flip) in moves.items():
        before, z = bodies[ref]
        bodies[ref] = (moved(ref, before), [mirror_z - z[1], mirror_z - z[0]] if flip else z)
        oldpads = {p.m_Uuid.AsString(): p for p in parents[ref].Pads()}
        for pad in parts[ref].Pads():
            expected = moved(ref, Point(xy(oldpads[pad.m_Uuid.AsString()])))
            max_pad_error = max(max_pad_error, expected.distance(Point(xy(pad))))
        if parts[ref].IsFlipped() != (bool(parents[ref].IsFlipped()) != flip):
            errors.append([ref, "wrong mounting face"])
    reports = {}
    courts = {
        n: (f.IsFlipped(), shape(f.GetCourtyard(pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd)))
        for n, f in parts.items()
    }
    for ref in moves:
        g, (lo, hi) = bodies[ref]
        obstacles = [
            (g.distance(geom), n)
            for n, (geom, (a, b)) in bodies.items()
            if n != ref and min(hi, b) > max(lo, a)
        ]
        gap, name = min(obstacles)
        collision = [
            n
            for n, (geom, (a, b)) in bodies.items()
            if n != ref and min(hi, b) > max(lo, a) and g.intersection(geom).area > 1e-7
        ]
        side, court = courts[ref]
        clearance, other = min(
            (court.distance(v), n)
            for n, (surf, v) in courts.items()
            if n != ref and surf == side and not v.is_empty
        )
        if collision or clearance < 1e-6 or not edge.covers(g):
            errors.append([ref, "material or courtyard intrusion", collision, clearance])
        reports[ref] = dict(
            face="B.Cu" if side else "F.Cu",
            body_z_mm=[lo, hi],
            body_to_outline_or_holes_mm=g.distance(edge.boundary),
            closest_material=name,
            material_gap_mm=gap,
            closest_courtyard=other,
            courtyard_gap_mm=clearance,
        )
    return dict(
        parent_board_sha256=hashlib.sha256(BOARD.read_bytes()).hexdigest(),
        candidate_sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(),
        maximum_native_pad_position_error_mm=max_pad_error,
        moved_footprints=reports,
        problems=errors,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("board", type=Path)
    p.add_argument("setup", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.write_text(json.dumps(verify(a.board, a.setup), indent=2) + "\n")
