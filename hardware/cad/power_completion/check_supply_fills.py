"""Check the retained layers, ground contacts and dedicated supply paths.

Run with the eight-layer and ten-layer project directories, respectively.
Connected sheets are checked independently of the net-level KiCad checks.
"""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Point, get_parts, STRtree

from check_feed_corridors import xy
from check_supply_planes import fill, TESTS
from check_supply_revision import remap, require, ANALOG, DIGITAL
from verify_routing import uid


def anchors(board):
    result = defaultdict(dict)
    layers = list(board.GetEnabledLayers().CuStack())
    pairs = {(z.GetNetname(), layer) for z in board.Zones() for layer in layers
             if z.IsOnLayer(layer) and not z.GetIsRuleArea() and z.GetNetname()
             and z.GetFilledPolysList(layer).OutlineCount()}
    for item in [*board.GetPads(), *board.GetTracks()]:
        net = item.GetNetname()
        if isinstance(item, (pcb.PAD, pcb.PCB_VIA)):
            sites = [item.GetPosition()]
        else:
            sites = [item.GetStart(), item.GetEnd()]
        for layer in layers:
            if (net, layer) in pairs and item.IsOnLayer(layer):
                for p in sites:
                    result[net, layer][uid(item), xy(p)] = Point(xy(p))
    return result


def compare(parent, candidate):
    files = [d / 'power_protection.kicad_pcb' for d in (parent, candidate)]
    old, new = [pcb.LoadBoard(str(p.resolve())) for p in files]
    retained = []
    for (net, layer), sites in sorted(anchors(old).items()):
        first, last = fill(old, net, layer), fill(new, net, remap(layer))
        trees = [STRtree(get_parts(x)) for x in (first, last)]
        count = 0
        missing, paths = [], defaultdict(lambda: defaultdict(list))
        for key, point in sorted(sites.items()):
            a, b = [tree.query(point, predicate='covered_by') for tree in trees]
            if not len(a):
                continue
            count += 1
            if not len(b):
                missing.append(key)
            else:
                paths[a[0]][b[0]].append(key)
        split = [list(group.values()) for group in paths.values() if len(group)>1]
        retained.append(dict(net=net, original_layer=old.GetLayerName(layer),
                             layer=new.GetLayerName(remap(layer)), contacts=count,
                             area_change_mm2=round(last.area-first.area, 5),
                             lost_contacts=missing, split_contacts=split))
    insets = {}
    for layer, (net, start, end) in TESTS.items():
        lid = old.GetLayerID(layer)
        a, b = fill(old, net, lid), fill(new, net, remap(lid))
        row = {}
        for gap in (0, .1, .2, .25, .3, .4):
            tests = [any(p.covers(Point(start)) and p.covers(Point(end))
                         for p in get_parts(copper.buffer(-gap) if gap else copper))
                     for copper in (a, b)]
            require(not tests[0] or tests[1], f'Lost inset at {layer}')
            row[f'{gap:.2f}'] = tests
        insets[new.GetLayerName(remap(lid))] = row
    log = json.loads((candidate/'supply-layout.json').read_text())
    source = set(map(tuple, json.loads((parent/'local23.json').read_text())['sink']))
    source.update(map(tuple, json.loads((parent/'local23.json').read_text())['src']))
    source.update({(175.5, 122.6), (176.5, 122.6)})
    destination = (19., 161.)
    stud = set(map(tuple, log['vias'].values())) - {(232.06, 137.99)}
    regulator = {(232.06, 137.99), (233.592488, 141.009731)}
    disconnect = {(55.750881, 121.246523), (56.497555, 121.266076),
                  (55.01034, 121.344017), (57.231979, 121.402193)}
    actual = []
    for layer in (pcb.In4_Cu, pcb.In5_Cu):
        for net, expected in [(DIGITAL, source | {destination}),
                              (ANALOG, regulator | stud | disconnect)]:
            region = fill(new, net, layer)
            sites = {xy(t.GetPosition()) for t in [*new.GetTracks(), *new.GetPads()]
                     if isinstance(t, (pcb.PCB_VIA, pcb.PAD)) and t.IsOnLayer(layer)
                     and t.GetNetname() == net and region.intersects(Point(xy(t.GetPosition())).buffer(.10))}
            main = [p for p in get_parts(region) if all(p.covers(Point(pt)) for pt in expected)]
            actual.append(dict(layer=new.GetLayerName(layer), net=net, terminals_mm=sorted(sites),
                               missing_mm=sorted(expected-sites), extra_mm=sorted(sites-expected),
                               one_fill=len(main)==1, area_mm2=round(region.area, 4)))
    return dict(parent_sha256=hashlib.sha256(files[0].read_bytes()).hexdigest(),
                board_sha256=hashlib.sha256(files[1].read_bytes()).hexdigest(),
                inherited=retained, original_insets_mm=insets, center_sheets=actual)


if __name__ == '__main__':
    data = compare(*(Path(arg) for arg in sys.argv[1:]))
    print(json.dumps(data, indent=2))
    require(all(not x['lost_contacts'] and not x['split_contacts'] for x in data['inherited']),
            'Recheck retained copper')
    require(all(x['one_fill'] and not x['extra_mm'] and not x['missing_mm']
                for x in data['center_sheets']), 'Recheck supply contacts')
