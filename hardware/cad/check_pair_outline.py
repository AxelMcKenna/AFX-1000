"""Compare nominal KiCad XY board profiles and same-side courtyards.

Usage: python check_pair_outline.py POWER_BOARD.kicad_pcb SIGNAL_BOARD.kicad_pcb
Requires KiCad 10 pcbnew and Shapely 2. Assumes shared board coordinates.
The screen excludes height, tolerances, wiring, fasteners and enclosure fit.
"""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Polygon, STRtree, union_all
from shapely.ops import nearest_points

SIDES = {'front': pcb.F_CrtYd, 'back': pcb.B_CrtYd}


def shape(poly):
    def ring(chain):
        return [(p.x / 1e6, p.y / 1e6) for p in chain.CPoints()]

    contours = [
        Polygon(ring(poly.COutline(i)), [ring(poly.CHole(i, j))
                                         for j in range(poly.HoleCount(i))])
        for i in range(poly.OutlineCount())
    ]
    return union_all(contours)


def read(path):
    board = pcb.LoadBoard(str(path.resolve()))
    edges = pcb.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(edges, False):
        raise ValueError(f'Failed to extract {path} outline')
    outline = shape(edges)
    if not outline.is_valid or outline.geom_type != 'Polygon':
        raise ValueError(f'Expected one continuous board in {path}')
    courts = {side: [] for side in SIDES}
    missing = []
    for part in board.GetFootprints():
        present = False
        for side, layer in SIDES.items():
            poly = part.GetCourtyard(layer)
            if poly.OutlineCount():
                region = shape(poly)
                if not region.is_valid:
                    raise ValueError(f'Invalid courtyard on {part.GetReference()}')
                courts[side].append((part.GetReference(), region))
                present = True
        if not present:
            missing.append(part.GetReference())
    info = dict(file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                profile_mm=list(outline.exterior.coords)[:-1],
                courtyards={side: len(items) for side, items in courts.items()},
                without_courtyard=sorted(missing))
    return outline, courts, info


def compare(power, signal):
    a, first, p = read(power)
    b, second, s = read(signal)
    sides = {}
    for side in SIDES:
        if not first[side] or not second[side]:
            raise ValueError(f'No {side} courtyard pairs')
        refs, regions = zip(*second[side])
        tree = STRtree(regions)
        near = []
        for ref, region in first[side]:
            for i in tree.query_nearest(region):
                near.append((round(region.distance(regions[i]), 6), ref, refs[i]))
        sides[side] = dict(minimum_gap_mm=min(near)[0],
                          closest_pairs=[dict(gap_mm=d, power_ref=u, signal_ref=v)
                                         for d, u, v in sorted(near)[:5]],
                          touching_or_overlapping=sum(d == 0 for d, _, _ in near))
    return dict(power=p, signal=s, outline_gap_mm=round(a.distance(b), 6),
                nearest_points_mm=[list(point.coords[0]) for point in nearest_points(a, b)],
                same_side_courtyards=sides, assembly_fit_verified=False)


if __name__ == '__main__':
    result = compare(*(Path(p) for p in sys.argv[1:]))
    print(json.dumps(result, indent=2))
    if not result['outline_gap_mm'] or any(
            x['touching_or_overlapping'] for x in result['same_side_courtyards'].values()):
        raise SystemExit(1)
