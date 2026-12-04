"""Measure clearance and header distances for rigid ±12 V gate-driver placements."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pcbnew
from shapely import Point, Polygon, box, union_all
from shapely.affinity import rotate, translate

from hardware.fabrication.capture_partial_board import polygons

# Keep the two FETs, isolated driver, bypass and bootstrap capacitors, gate
# resistor, gate-to-source resistor, and timer resistor at their relative poses.
GROUPS = {
    "P12": ("E_Q5", "E_Q6", "E_U3", "E_C9", "E_C10", "E_C11", "E_R17", "E_R18", "E_R19"),
    "N12": ("E_Q7", "E_Q8", "E_U4", "E_C13", "E_C14", "E_C15", "E_R25", "E_R26", "E_R27"),
}
HEADER_PIN = {"P12": "4", "N12": "5"}
PITCH = 0.5
WINDOW = (19, 108, 115, 170)


def polygon_union(native):
    return union_all([Polygon(part["outer"], part["holes"]) for part in polygons(native)])


def clear_centers(x, y, relative_members, obstacles, clearance):
    clear = np.ones((len(y), len(x)), dtype=bool)
    for shape, (bottom, top) in relative_members:
        left, low, right, high = shape.bounds
        for _, (x0, y0, x1, y1), (z0, z1) in obstacles:
            if min(top, z1) <= max(bottom, z0):
                continue
            # Only evaluate offsets near this obstacle. Bounding boxes enclose all
            # parts at these quarter-turns. Round the keepaway corners radially.
            i, j = x.searchsorted((x0-right-clearance, x1-left+clearance))
            k, m = y.searchsorted((y0-high-clearance, y1-low+clearance))
            dx = np.maximum(np.maximum(x0-right-x[i:j], x[i:j]+left-x1), 0)
            dy = np.maximum(np.maximum(y0-high-y[k:m], y[k:m]+low-y1), 0)
            clear[k:m, i:j] &= dy[:, None]**2 + dx**2 >= clearance**2 - 1.e-9
    rows, cols = np.nonzero(clear)
    return zip(x[cols], y[rows])


def measure(project, rail):
    source = project / "power_protection.kicad_pcb"
    capture_file = project / "capture.json"
    capture = json.loads(capture_file.read_text())
    board = pcbnew.LoadBoard(str(source.resolve()))
    outline = pcbnew.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(outline, False):
        raise ValueError("The native board outline is open")
    physical = next(b for b in capture["boards"] if b["id"] == "power")
    holes = union_all([Point(x, y).buffer(d / 2) for x, y, d in physical["holes"]])
    substrate = polygon_union(outline).difference(holes)
    names = GROUPS[rail]
    members = [(box(*b), z) for ref, b, z in capture["component_envelopes"] if ref in names]
    if len(members) != len(names):
        raise ValueError("The switch or local gate-drive envelope is missing")
    bodies = capture["component_envelopes"] + capture["rear_body_envelopes"] + capture["tail_envelopes"]
    bodies += [(r["id"], r["xy"], r["z"]) for r in capture["context"] if "xy" in r and "z" in r]
    obstacles = [(ref, b, z) for ref, b, z in bodies if ref not in names]

    pin = HEADER_PIN[rail]
    legs = [(f"{names[0]}:3", f"E_J1:{pin}"), (f"{names[1]}:3", f"E_J3:{pin}")]
    terminals = {key: [] for leg in legs for key in leg}
    footprints = {f.GetReference(): f for f in board.GetFootprints()}
    pos = footprints[names[0]].GetPosition()
    origin = (pos.x / 1e6, pos.y / 1e6)
    for key, shapes in terminals.items():
        ref, number = key.split(":")
        for pad in footprints[ref].Pads():
            if pad.GetNumber() == number:
                poly = pcbnew.SHAPE_POLY_SET()
                pad.TransformShapeToPolygon(poly, pcbnew.F_Cu, 0, 1000, pcbnew.ERROR_OUTSIDE)
                poly.Simplify()
                shapes.append(polygon_union(poly))
        if not shapes:
            raise ValueError(f"Missing solder land for {key}")
    lands = {key: union_all(parts) for key, parts in terminals.items()}
    current = [lands[src].distance(lands[dest]) for src, dest in legs]

    x = np.arange(WINDOW[0], WINDOW[2] + PITCH / 2, PITCH)
    y = np.arange(WINDOW[1], WINDOW[3] + PITCH / 2, PITCH)
    def sweep(clearance):
        survey = []
        best = None
        for angle in (0, 90, 180, 270):
            def relative(shape):
                rotated = rotate(shape, angle, origin=origin)
                return translate(rotated, -origin[0], -origin[1])

            relative_members = [(relative(shape), z) for shape, z in members]
            bodies_union = union_all([shape for shape, _ in relative_members])
            terminals_to_header = [(relative(lands[src]), lands[dest]) for src, dest in legs]
            eligible = 0
            for cx, cy in clear_centers(x, y, relative_members, obstacles, clearance):
                if not substrate.covers(translate(bodies_union, cx, cy)):
                    continue
                eligible += 1
                gaps = [translate(src, cx, cy).distance(dest) for src, dest in terminals_to_header]
                if best is None or sum(gaps) < best["total_gap_mm"]:
                    best = dict(anchor_xy_mm=[cx, cy], rotation_deg=angle, gaps_mm=gaps, total_gap_mm=sum(gaps))
            survey.append(dict(rotation_deg=angle, tested=len(x)*len(y), envelopes_and_board_clear=eligible))
        return dict(minimum_envelope_gap_mm=clearance, counts=survey, shortest_total_land_gap=best)

    present = min((shape.distance(box(*b)), fixed_ref) for shape, (z0, z1) in members
                  for fixed_ref, b, (low, high) in obstacles if min(z1, high) > max(z0, low))
    if not substrate.covers(union_all([shape for shape, _ in members])):
        raise ValueError("A currently installed envelope extends outside the substrate")
    return dict(board_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                capture_sha256=hashlib.sha256(capture_file.read_bytes()).hexdigest(), rail=rail,
                members=names, anchor=names[0], original_xy_mm=origin, original_leg_gaps_mm=current,
                pitch_mm=PITCH, window_mm=WINDOW, original_minimum_external_envelope_gap_mm=present[0],
                nearest_fixed_envelope=present[1], screens=[sweep(.15), sweep(.20)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("rail", choices=GROUPS)
    args = parser.parse_args()
    print(json.dumps(measure(args.project, args.rail), indent=2))
