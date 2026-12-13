"""Compare the power board against the prior rear-spreader revision.

Run with KiCad 10 Python bindings and Shapely 2. All feed and mounting checks
must also be repeated with the saved board and exported artwork.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import LineString, Point, STRtree, get_parts, line_merge, union_all

from check_feed_changes import outlines
from check_feed_corridors import xy
from check_supply_fills import anchors
from check_supply_planes import fill
from check_supply_revision import require
from check_thermal_regions import shape
from verify_routing import pad_groups, placements, tracks, uid

GROUND = 'PWR_AGND'


def nm(point):
    return tuple(round(x * 1e6) for x in point)


def guards(old, new, log):
    prior, current = outlines(old), outlines(new)
    require(len(log) == 13, 'Expected thirteen power bearings')
    keepouts = {uid(z): z for z in new.Zones() if z.GetIsRuleArea()}
    names = set()
    for key, entry in log.items():
        zone = keepouts[key]
        current.pop(key)
        ref = entry['ref']
        names.add(ref)
        anchor = new.FindFootprintByReference(ref)
        center = Point(entry['center'])
        require(xy(anchor.GetPosition()) == tuple(entry['center']), ref)
        require(list(zone.GetLayerSet().Seq()) == [pcb.F_Cu], ref)
        require(zone.GetDoNotAllowTracks() and zone.GetDoNotAllowVias()
                and zone.GetDoNotAllowZoneFills(), ref)
        region = shape(zone.Outline())
        require(region.contains(center) and region.boundary.distance(center) >= 2.4, ref)
        require(region.area < 18.12, 'Oversize keepout')
    require(names == {'N_H101', 'N_H102'} | {f'H_NEW{i}' for i in range(1, 12)}, 'Mount inventory')
    require(current == prior, 'Existing zone boundaries or settings changed')


def check_fills(old, new, vias):
    a, b = anchors(old), anchors(new)
    require(a.keys() == b.keys(), 'Net or layer fill inventory changed')
    summary = []
    transfers = []
    for (net, layer), locations in sorted(a.items()):
        before, after = [fill(board, net, layer) for board in (old, new)]
        old_tree, new_tree = [STRtree(get_parts(copper)) for copper in (before, after)]
        groups = defaultdict(set)
        count = 0
        lost = []
        for key in locations.keys() & b[net, layer].keys():
            point = locations[key]
            ix = old_tree.query(point, predicate='covered_by')
            if len(ix) == 0:
                continue
            count += 1
            iy = new_tree.query(point, predicate='covered_by')
            if len(iy) == 0:
                lost.append(key)
            else:
                groups[ix[0]].add(iy[0])
        for key, record in vias.items():
            if record['net'] != net:
                continue
            src, dst = [Point(record[k]) for k in ('before', 'after')]
            if before.covers(src) or after.covers(dst):
                transfers.append(dict(via=key, layer=old.GetLayerName(layer), net=net,
                                      before=before.covers(src), after=after.covers(dst)))
        summary.append(dict(layer=old.GetLayerName(layer), net=net, contacts=count,
                            lost=sorted(lost), splits=sum(len(v) > 1 for v in groups.values()),
                            area_delta_mm2=round(after.area - before.area, 6)))
    return summary, transfers


def check_chains(old, new, log):
    before, after = tracks(old), tracks(new)
    removed, created = set(), set()
    transfers = {}
    for key, row in log['vias'].items():
        a, b = before[key], after[key]
        src, dst = nm(row['before']), nm(row['after'])
        require(a[0] == b[0] == row['net'] and a[1:3] == (src, src) and b[1:3] == (dst, dst)
                and a[3:] == b[3:] and a[5] == 300000, 'Unexpected via change')
        transfers[row['net'], src] = dst
    # Measure projections only where there is an adjacent designated ground layer.
    refs = {pcb.F_Cu: pcb.In1_Cu, pcb.In2_Cu: pcb.In1_Cu,
            pcb.In7_Cu: pcb.In8_Cu, pcb.B_Cu: pcb.In8_Cu}
    planes = {(phase, layer): fill(board, GROUND, layer)
              for phase, board in [('old', old), ('new', new)] for layer in set(refs.values())}
    results = []
    for row in log['chains']:
        net = row['net']
        layer = old.GetLayerID(row['layer'])
        width = round(row['width'] * 1e6)
        endpoints = {}
        result = dict(net=net, layer=row['layer'], width_mm=row['width'])
        for phase, records, changed in [('old', before, removed), ('new', after, created)]:
            degree = Counter()
            lines = []
            for key, segment in row[phase].items():
                a, b = map(nm, segment)
                require(a != b and records[key] == (net, a, b, layer, width, None), key)
                require(key not in changed, 'Repeated track identifier')
                changed.add(key)
                degree.update([a, b])
                lines.append(LineString(segment))
            endpoints[phase] = {p for p, d in degree.items() if d == 1}
            require(len(endpoints[phase]) == 2 and max(degree.values()) <= 2, 'Unexpected branch')
            merged = line_merge(union_all(lines))
            require(merged.geom_type == 'LineString' and merged.is_simple and
                    abs(merged.length - sum(line.length for line in lines)) < 1e-6,
                    'Disconnected or overlapping replacement chain')
            result[phase + '_mm'] = round(sum(segment.length for segment in lines), 5)
            if layer in refs:
                outside = union_all(lines).difference(planes[phase, refs[layer]]).length
                result[phase + '_outside_ground_mm'] = round(outside, 5)
        require({transfers.get((net, p), p) for p in endpoints['old']} == endpoints['new'],
                'Changed endpoint without a matching via')
        results.append(result)
    require(before.keys() - after.keys() == removed and after.keys() - before.keys() == created,
            'Trace inventory')
    retained = before.keys() & after.keys()
    require({k for k in retained if before[k] != after[k]} == log['vias'].keys(), 'Unlogged change')
    return dict(removed_tracks=len(removed), new_tracks=len(created), moved_vias=len(log['vias']),
                through_vias=sum(v[5] is not None for v in after.values()), paths=results)


def compare(parent, candidate):
    paths = [folder / 'power_protection.kicad_pcb' for folder in (parent, candidate)]
    for ext in ('kicad_sch', 'kicad_pro', 'kicad_dru'):
        for p in parent.glob('*.' + ext):
            require(p.read_bytes() == (candidate / p.name).read_bytes(), p.name)
    old, new = [pcb.LoadBoard(str(p.resolve())) for p in paths]
    require(placements(old) == placements(new), 'Footprint movement')
    require(old.GetCopperLayerCount() == new.GetCopperLayerCount() == 10, 'Layer count')
    log = json.loads((candidate / 'mount-changes.json').read_text())
    guards(old, new, log['keepouts'])
    thermal = json.loads((parent / 'changes.json').read_text())['spreaders']
    for key in thermal:
        polygons = []
        for b in (old, new):
            z = next(item for item in b.Zones() if uid(item) == key)
            polygons.append(shape(z.GetFilledPolysList(pcb.B_Cu)))
        require(polygons[0].equals(polygons[1]), 'Rear spreader fill changed')
    prior_vias = {uid(v): xy(v.GetPosition()) for v in old.GetTracks() if isinstance(v, pcb.PCB_VIA)}
    measured = json.loads((parent / 'spreaders.json').read_text())
    fixed = {tuple(pt) for row in measured['contacts'].values() for pt in row['via_centers_mm']}
    require(not fixed.intersection(prior_vias[key] for key in log['vias']), 'Spreader via moved')
    delta = check_chains(old, new, log)
    pins, groups = pad_groups(old)
    require((pins, groups) == pad_groups(new), 'Changed pad assignments or physical groups')
    fills, moves = check_fills(old, new, log['vias'])
    require(len(moves) == 4 and {m['layer'] for m in moves} ==
            {'In1.Cu', 'In6.Cu', 'In7.Cu', 'In8.Cu'} and
            all(m['before'] and m['after'] and m['net'] == GROUND for m in moves),
            'Displaced ground contact')
    return dict(parent_sha256=sha256(paths[0].read_bytes()).hexdigest(),
                board_sha256=sha256(paths[1].read_bytes()).hexdigest(),
                footprints=len(placements(new)), assigned_pads=len(pins),
                unchanged_spreaders=len(thermal), retained_spreader_vias=len(fixed),
                physical_groups=len(set(groups.values())), keepouts=len(log['keepouts']),
                fills=fills, via_fill_contacts=moves,
                stationary_fill_contacts=sum(r['contacts'] for r in fills), **delta)


if __name__ == '__main__':
    data = compare(*(Path(p) for p in sys.argv[1:]))
    print(json.dumps(data, indent=2))
    require(all(not r['lost'] and not r['splits'] for r in data['fills']),
            'Verify displaced fill contacts')
