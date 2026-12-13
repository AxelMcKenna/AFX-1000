"""Local square courtyard and hole clearance screen for the two source studs.

Run with a board directory. This permits rerouting the stud's own feed.
Retains other-net traces, existing vias and pads, and front courtyards.
Excludes zone fills, mask, hardware, board edge and enclosure clearance.
"""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pcbnew as pcb
import shapely as sh

from check_feed_corridors import obstacles, polygons, xy


def measure(folder):
    board_path = folder / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(board_path.resolve()))
    shapes = list(obstacles(board))
    front = [(f.GetReference(), p) for f in board.GetFootprints()
             for p in polygons(f.GetCourtyard(pcb.F_CrtYd))]
    rows = {}
    for stud, ref, pin in [('P_J23', 'P_L20', '2'), ('P_J24', 'P_U22', '10')]:
        fp = board.FindFootprintByReference(stud)
        pad = board.FindFootprintByReference(ref).FindPadByNumber(pin)
        center = sh.Point(xy(fp.GetPosition()))
        origin = sh.Point(xy(pad.GetPosition()))
        net = pad.GetNetname()
        if fp.FindPadByNumber('1').GetNetname() != net:
            raise ValueError('Stud and source nets differ')
        half = 5.0   # 9.99 mm courtyard rounded up to 10 mm
        radius = 31
        x, y = origin.coords[0]
        a, b = np.meshgrid(np.arange(x-radius, x+radius, .25),
                           np.arange(max(y-radius, 114.5), y+radius, .25))
        keep = (a-x)**2+(b-y)**2 < radius**2
        a, b = a[keep], b[keep]
        for name, p in front:
            if name == stud or p.distance(origin) > radius+8:
                continue
            x0, y0, x1, y1 = p.bounds
            keep = (a+half <= x0) | (b+half <= y0) | (a-half >= x1) | (b-half >= y1)
            a, b = a[keep], b[keep]
        pts = sh.points(a, b)
        blocked = np.zeros(len(pts), dtype=bool)
        for item, p in shapes:
            if isinstance(item, pcb.PAD) and item.GetParentFootprint().GetReference() == stud:
                continue
            if isinstance(item, pcb.ZONE) or p.distance(origin) > radius+5:
                continue
            if isinstance(item, pcb.PAD) and not item.IsOnLayer(pcb.F_Cu) and not item.IsOnLayer(pcb.B_Cu):
                continue
            # NPTH radius 2.1, land radius 4.25, 0.20 clearance plus 0.01 margin.
            gap = 4.46 if item.IsOnLayer(pcb.F_Cu) and item.GetNetname() != net else 2.31
            x0, y0, x1, y1 = p.bounds
            test = (a+gap > x0) & (b+gap > y0) & (a-gap < x1) & (b-gap < y1)
            blocked[test] |= sh.distance(pts[test], p) < gap
        def nearest(points):
            if not len(points):
                return None
            best = points[np.argmin(sh.distance(points, origin))]
            return dict(center_mm=[round(v, 5) for v in best.coords[0]],
                        distance_mm=round(origin.distance(best), 4))
        rows[stud] = dict(source=f'{ref}.{pin}', current_mm=round(center.distance(origin), 4),
                          courtyard_only=nearest(pts), with_copper=nearest(pts[~blocked]))
    return dict(board_sha256=hashlib.sha256(board_path.read_bytes()).hexdigest(),
                pitch_mm=.25, radius_mm=radius, minimum_y_mm=114.5, results=rows)


if __name__ == '__main__':
    print(json.dumps(measure(Path(sys.argv[1])), indent=2))
