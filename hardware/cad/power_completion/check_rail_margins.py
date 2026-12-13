"""Compare local supply fill around common pads and through vias.

Usage: python check_rail_margins.py PARENT_DIRECTORY CANDIDATE_DIRECTORY
Each negative buffer is applied to one KiCad filled zone union in isolation.
Paths through tracks, barrels and other layers are outside this screen.
"""

import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Point, STRtree

from check_supply_planes import fill


RAILS = ('PWR_P19', 'PWR_N12_SOURCE', 'PWR_N19_SOURCE')


def load(folder):
    file = folder / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(file.resolve()))
    return board, hashlib.sha256(file.read_bytes()).hexdigest()


def centers(board, net, layer):
    probes = set()
    for item in [*board.GetPads(), *board.GetTracks()]:
        if not isinstance(item, (pcb.PAD, pcb.PCB_VIA)):
            continue
        if item.GetNetname() == net and item.IsOnLayer(layer):
            probes.add(tuple(v / 1e6 for v in item.GetPosition()))
    return probes


def pairs(region, sites):
    tree = STRtree(list(getattr(region, 'geoms', [region])))
    groups = {}
    for i, xy in enumerate(sites):
        for part in tree.query(Point(xy), predicate='covered_by'):
            groups.setdefault(int(part), []).append(i)
    return {pair for members in groups.values() for pair in combinations(members, 2)}


def compare(parent, candidate):
    old, before = load(parent)
    new, after = load(candidate)
    rows = []
    for net in RAILS:
        for layer in old.GetEnabledLayers().CuStack():
            if not any(z.GetNetname() == net and z.IsOnLayer(layer) and not z.GetIsRuleArea()
                       and z.GetFilledPolysList(layer).OutlineCount() for z in old.Zones()):
                continue
            a = fill(old, net, layer)
            b = fill(new, net, layer)
            sites = sorted(centers(old, net, layer) & centers(new, net, layer))
            sites = [p for p in sites if a.covers(Point(p))]
            checks = {}
            for inset in (0, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4):
                x, y = (pairs(poly.buffer(-inset) if inset else poly, sites) for poly in (a, b))
                checks[f'{inset:.2f}'] = dict(parent_pairs=len(x), candidate_pairs=len(y),
                                             lost_pairs=sorted(x - y), gained_pairs=sorted(y - x))
            rows.append(dict(net=net, layer=old.GetLayerName(layer), centers_mm=sites,
                             area_change_mm2=round(b.area - a.area, 5), inset_mm=checks))
    if {row['net'] for row in rows} != set(RAILS):
        raise ValueError('Missing rail coverage')
    return dict(parent_sha256=before, board_sha256=after, layers=rows)


if __name__ == '__main__':
    report = compare(*(Path(arg) for arg in sys.argv[1:]))
    print(json.dumps(report, indent=2))
    if any(row['inset_mm']['0.00']['lost_pairs'] for row in report['layers']):
        raise SystemExit('Supply contacts separated on an original fill')
