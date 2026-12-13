"""Project the standalone P03 rear thermal contacts onto the combined power board.

Run with KiCad 10 Python bindings and Shapely 2. Both layouts must have
the corresponding front devices. Registration follows each device separately.
No assumption is made about clamping, pad thickness or the final heat sink.
"""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Polygon, box, union_all
from shapely.affinity import rotate, translate

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from hardware.cad.check_pair_outline import shape
from hardware.electronics.power_distribution.p03.spec import OUTLINE, ROOT, THERMAL_REGIONS


def pose(board, name):
    part = board.FindFootprintByReference(name)
    if not part or part.GetLayer() != pcb.F_Cu:
        raise ValueError(f"Expected {name} on front")
    x, y = part.GetPosition()
    return x / 1e6, y / 1e6, part.GetOrientationDegrees()


def compare(folder):
    source = ROOT / "power_p03.kicad_pcb"
    target = folder.resolve() / "power_protection.kicad_pcb"
    old = pcb.LoadBoard(str(source))
    board = pcb.LoadBoard(str(target))
    courts = {}
    for fp in board.GetFootprints():
        rear = fp.GetCourtyard(pcb.B_CrtYd)
        if rear.OutlineCount():
            courts[fp.GetReference()] = shape(rear)
    edges = pcb.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(edges, False):
        raise ValueError("Missing profile")
    profile = shape(edges)
    # P03 dimensions are relative to the profile. Its PCB uses a drawing offset.
    original = pcb.SHAPE_POLY_SET()
    if not old.GetBoardPolygonOutlines(original, False):
        raise ValueError("Missing source profile")
    bound = shape(original)
    ox, oy = bound.bounds[:2]
    if not translate(bound, -ox, -oy).equals(Polygon(OUTLINE)):
        raise ValueError("Standalone P03 profile does not match its specification")
    regions = {}
    touched = set()
    close = set()
    for name, bounds in THERMAL_REGIONS.items():
        x, y, a = pose(old, name)
        x, y = x - ox, y - oy
        ref = "P_" + name
        u, v, b = pose(board, ref)
        local = translate(box(*bounds), -x, -y)
        region = translate(rotate(local, a - b, origin=(0, 0)), u, v)
        overlaps = {r: poly.intersection(region) for r, poly in courts.items()
                    if poly.intersects(region)}
        touched.update(overlaps)
        margins = {r: round(region.distance(poly), 6) for r, poly in courts.items()
                   if r not in overlaps and region.distance(poly) < .15 - 1e-6}
        close.update(margins)
        regions[ref] = {
            "source_pose_mm_deg": [round(x, 6), round(y, 6), a],
            "candidate_pose_mm_deg": [u, v, b],
            "projection_bounds_mm": [round(z, 6) for z in region.bounds],
            "outside_profile_mm2": round(region.difference(profile).area, 6),
            "overlapping_back_courtyards_mm2": {
                r: round(p.area, 6) for r, p in sorted(overlaps.items())},
            "additional_gaps_below_0p15_mm": dict(sorted(margins.items())),
            "area_mm2": round(region.area, 6),
            "intersecting_area_mm2": round(union_all(list(overlaps.values())).area, 6),
        }
    return {
        "board_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "standalone_board_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "source_profile_origin_mm": [ox, oy],
        "projected_regions": regions,
        "unique_intersecting_courtyards": len(touched),
        "additional_courtyards_within_0p15_mm": sorted(close - touched),
        "installed_fit_verified": False,
    }


if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1])), indent=2))
