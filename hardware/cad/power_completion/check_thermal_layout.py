"""Compare a rear placement revision against the routed 10-layer board.

Run with KiCad 10 Python bindings and Shapely 2. The JSON ledger identifies
each changed footprint and trace. Physical groups are compared by pad UUID.
"""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import LineString, Point, STRtree, box, get_parts
from shapely.affinity import rotate, translate

from check_feed_changes import outlines
from check_feed_corridors import xy
from check_supply_fills import anchors
from check_supply_planes import fill
from check_supply_revision import require
from check_thermal_regions import shape
from verify_routing import pad_groups, placements, tracks, uid


def nm(value):
    return round(value * 1e6)


def verify_segments(board, segments):
    data = tracks(board)
    reference = fill(board, 'PWR_AGND', pcb.In8_Cu)
    totals = defaultdict(lambda: [0.0, 0.0])
    for key, (net, start, end, width) in segments.items():
        a, b = (tuple(map(nm, pt)) for pt in (start, end))
        require(data[key] == (net, a, b, pcb.B_Cu, nm(width), None), f'Unexpected trace {key}')
        segment = LineString([start, end])
        totals[net][0] += segment.length
        totals[net][1] += segment.difference(reference).length
    return {net: dict(length_mm=round(val[0], 6), outside_In8_ground_mm=round(val[1], 6))
            for net, val in sorted(totals.items())}


def verify_fills(old, new):
    """Measure stationary contacts. Moved lands are checked with pad_groups."""
    prior, current = anchors(old), anchors(new)
    require(prior.keys() == current.keys(), 'Filled layer or net set changed')
    rows = []
    for (net, layer), sites in sorted(prior.items()):
        before, after = [fill(b, net, layer) for b in (old, new)]
        delta = after.area - before.area
        if layer == pcb.In8_Cu and net == 'PWR_AGND':
            # KiCad rounds seams between same-net polygons to nanometres.
            # Ignore only sub-micron clipping artifacts at shared edges.
            loss = before.difference(after.buffer(.00001)).area
            require(loss < 1e-5, f'In8 ground lost {loss} mm2')
        elif layer != pcb.B_Cu:
            require(before.equals_exact(after, 0) or before.equals(after),
                    f'Non-rear fill changed on {net}, {layer}')
        trees = [STRtree(get_parts(p)) for p in (before, after)]
        count, groups = 0, defaultdict(set)
        lost = []
        for key in sorted(sites.keys() & current[net, layer].keys()):
            prev, now = [tree.query(sites[key], predicate='covered_by') for tree in trees]
            if len(prev):
                count += 1
                if not len(now):
                    lost.append(key)
                else:
                    groups[prev[0]].add(now[0])
        rows.append(dict(layer=old.GetLayerName(layer), net=net,
                         area_delta_mm2=round(delta, 6), contacts=count, lost=lost,
                         splits=sum(len(s) > 1 for s in groups.values())))
    return rows


def compare(parent, candidate):
    paths = [folder / 'power_protection.kicad_pcb' for folder in (parent, candidate)]
    old, new = [pcb.LoadBoard(str(p.resolve())) for p in paths]
    log = json.loads((candidate / 'changes.json').read_text())
    for ext in ('kicad_sch', 'kicad_pro', 'kicad_dru'):
        for path in parent.glob('*.' + ext):
            require(path.read_bytes() == (candidate / path.name).read_bytes(), path.name)
    require(old.GetCopperLayerCount() == new.GetCopperLayerCount() == 10, 'Layer count')
    before, after = outlines(old), outlines(new)
    if 'bypass_zone' in log:
        spec = log['bypass_zone']
        extra = after.pop(spec['uuid'])
        require(extra[0] == spec['net'] == 'PWR_P19_SRC'
                and extra[2:6] == ('19 V output bypass', 475, 250000, 200000)
                and not extra[7] and extra[8] == [list(map(tuple, spec['polygon']))],
                'Check bypass outline')
        zone = next(z for z in new.Zones() if uid(z) == spec['uuid'])
        require(list(zone.GetLayerSet().Seq()) == [pcb.B_Cu], 'Unexpected bypass layer')
    for key, spec in log.get('ground', {}).items():
        row = after.pop(key)
        require(row[0] == 'PWR_AGND' and row[2:6] == (spec['name'], 2000, 200000, 200000)
                and not row[7] and row[8] == [list(map(tuple, spec['polygon']))],
                'Check reference polygon')
        zone = next(z for z in new.Zones() if uid(z) == key)
        require(list(zone.GetLayerSet().Seq()) == [pcb.In8_Cu], 'Wrong reference layer')
    for key, spec in log.get('spreaders', {}).items():
        row = after.pop(key)
        require(row[0] == 'PWR_AGND' and row[2:6] == (spec['name'], 3, 250000, 250000)
                and not row[7] and row[8] == [list(map(tuple, spec['polygon']))],
                'Check ground spreader outline')
        zone = next(z for z in new.Zones() if uid(z) == key)
        require(list(zone.GetLayerSet().Seq()) == [pcb.B_Cu], 'Wrong spreader layer')
    require(before == after, 'Zone settings or outlines changed')
    poses = placements(old), placements(new)
    require(poses[0].keys() == poses[1].keys(), 'Footprint inventory')
    changes = log['placements']
    found = set()
    for key, entry in poses[0].items():
        if poses[1][key] == entry:
            continue
        ref = entry[0]
        for pose, phase in zip(poses, ['before', 'after']):
            x, y, angle = changes[ref][phase]
            require(pose[key] == (ref, (nm(x), nm(y)), angle, pcb.B_Cu), ref)
        found.add(ref)
    require(found == changes.keys(), 'Placement ledger')
    prior, current = tracks(old), tracks(new)
    require(prior.keys() - current.keys() == log['removed'].keys(), 'Removed tracks')
    require(current.keys() - prior.keys() == log['created'].keys(), 'New tracks')
    retained = prior.keys() & current.keys()
    require(all(prior[k] == current[k] for k in retained), 'Unlogged copper change')
    lengths = [verify_segments(board, log[phase]) for board, phase in
               ((old, 'removed'), (new, 'created'))]
    pins, groups = pad_groups(old)
    updated, active = pad_groups(new)
    require(groups == active and pins.keys() == updated.keys(), 'Connectivity groups')
    for key, (ref, pin, net, position, layers) in pins.items():
        if ref in changes:
            x, y, a = changes[ref]['before']
            u, v, b = changes[ref]['after']
            center = Point(position[0] / 1e6, position[1] / 1e6)
            shifted = translate(rotate(center, a - b, origin=(x, y)), u - x, v - y)
            position = (nm(shifted.x), nm(shifted.y))
        require(updated[key] == (ref, pin, net, position, layers), f'{ref}.{pin}')
    thermal = json.loads((candidate / 'thermal-regions.json').read_text())
    digest = sha256(paths[1].read_bytes()).hexdigest()
    require(thermal['board_sha256'] == digest, 'Stale projection')
    regions = {name: box(*data['projection_bounds_mm'])
               for name, data in thermal['projected_regions'].items()}
    clearance = {}
    for ref in sorted(found):
        court = shape(new.FindFootprintByReference(ref).GetCourtyard(pcb.B_CrtYd))
        gap, name = min((court.distance(area), name) for name, area in regions.items())
        require(gap >= .15 - 1e-6, f'Margin for {ref}')
        clearance[ref] = dict(device=name, gap_mm=round(gap, 5))
    fills = verify_fills(old, new)
    return dict(parent_sha256=sha256(paths[0].read_bytes()).hexdigest(), board_sha256=digest,
                footprints=len(poses[0]), assigned_pads=len(pins), physical_groups=len(set(groups.values())),
                unchanged_tracks_and_vias=len(retained), unchanged_zones=len(list(old.Zones())),
                unchanged_vias=sum(t[5] is not None for t in prior.values()),
                margins=clearance, removed_paths=lengths[0], added_paths=lengths[1],
                fills=fills, stationary_fill_contacts=sum(r['contacts'] for r in fills))


if __name__ == '__main__':
    result = compare(*(Path(p) for p in sys.argv[1:]))
    print(json.dumps(result, indent=2))
    require(all(not r['lost'] and not r['splits'] for r in result['fills']),
            'Investigate individual fill contacts')
