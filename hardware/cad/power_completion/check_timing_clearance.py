"""Screen the startup capacitors against the P03 U20 thermal contact projection.

Run with KiCad 10 pcbnew and Shapely 2. Pass the candidate directory.
The standalone P03 board places U20 at (47, 13) with zero rotation.
This maps its contact rectangle into the consolidated PCB's XY frame.
It cannot establish the actual enclosure or thermal interface geometry.
"""

import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import box
from shapely.affinity import rotate, translate

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from hardware.cad.check_pair_outline import shape
from hardware.electronics.power_distribution.p03.spec import THERMAL_REGIONS


def screen(candidate):
    path = candidate / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path.resolve()))
    reg = board.FindFootprintByReference('P_U20')
    if reg.GetLayer() != pcb.F_Cu:
        raise ValueError('Unexpected regulator layer')
    center = tuple(v / 1e6 for v in reg.GetPosition())
    angle = reg.GetOrientationDegrees()
    contact = translate(box(*THERMAL_REGIONS['U20']), -47, -13)
    region = translate(rotate(contact, -angle, origin=(0, 0)), *center)
    clearances, overlaps = {}, {}
    for fp in board.GetFootprints():
        poly = fp.GetCourtyard(pcb.B_CrtYd)
        if not poly.OutlineCount():
            continue
        ref = fp.GetReference()
        court = shape(poly)
        if ref in ('N_C92', 'N_C95'):
            clearances[ref] = round(court.distance(region), 6)
        if region.intersects(court):
            overlaps[ref] = round(court.intersection(region).area, 6)
    report = dict(board_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  assumption='Standalone P03 U20 rectangle follows regulator position and rotation',
                  regulator_center_mm=center, angle_deg=angle,
                  projected_bounds_mm=region.bounds, timing_courtyard_gaps_mm=clearances,
                  overlapping_back_courtyards_mm2=dict(sorted(overlaps.items())))
    print(json.dumps(report, indent=2))
    if len(clearances) != 2 or min(clearances.values()) < 0.15:
        raise SystemExit('Capacitor misses the P03 placement margin')


if __name__ == '__main__':
    screen(Path(sys.argv[1]))
