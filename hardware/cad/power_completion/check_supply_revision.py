"""Compare the ten-layer supply option against native-routes-3.

Pass the parent and candidate directories. Uses KiCad 10 pcbnew, Shapely 2
and the connectivity routines from verify_routing. Old In4 through In6 move
two positions towards the back. Layer remapping is checked explicitly.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Point, Polygon, get_parts, STRtree, union_all

from check_feed_changes import outlines
from check_feed_corridors import xy
from check_supply_planes import fill
from verify_routing import land_clearance, open_pairs, pad_groups, placements, tracks, uid

DIGITAL = 'PWR_5V_DIG_SRC'
ANALOG = 'PWR_V5_REG_SRC'
SHIFT = {pcb.In4_Cu: pcb.In6_Cu, pcb.In5_Cu: pcb.In7_Cu, pcb.In6_Cu: pcb.In8_Cu}
ADDED = {pcb.In4_Cu, pcb.In5_Cu}


def require(test, message):
    if not test:
        raise ValueError(message)


def remap(layer):
    return SHIFT.get(layer, layer)


def compare(parent, candidate):
    paths = [d / 'power_protection.kicad_pcb' for d in (parent, candidate)]
    old, new = [pcb.LoadBoard(str(p.resolve())) for p in paths]
    spec = json.loads((candidate / 'supply-layout.json').read_text())
    require(old.GetCopperLayerCount() == 8 and new.GetCopperLayerCount() == 10, 'Check stack')
    require(placements(old) == placements(new), 'Placement changed')
    previous = list(old.GetEnabledLayers().CuStack())
    current = list(new.GetEnabledLayers().CuStack())

    def mask(item, layers):
        return {layer for layer in layers if item.IsOnLayer(layer)}

    def translated(item):
        enabled = mask(item, previous)
        return set(current) if enabled == set(previous) else {remap(i) for i in enabled}

    for p in parent.glob('*.kicad_sch'):
        text = p.read_text()
        if p.name == 'F_fan_power_health.kicad_sch':
            before, after = spec['fan_note']
            require(text.count(before) == 1, 'Unexpected fan note')
            text = text.replace(before, after)
        require(text == (candidate / p.name).read_text(), f'Schematic changed in {p.name}')
    for ext in ('kicad_pro', 'kicad_dru'):
        p = parent / ('power_protection.' + ext)
        require(p.read_bytes() == (candidate / p.name).read_bytes(), f'Project changed in {ext}')

    prior, updated = tracks(old), tracks(new)
    for key, (n, a, b, layer, w, d) in prior.items():
        require(updated.get(key) == (n, a, b, remap(layer), w, d), f'Changed track or via {key}')
    added = updated.keys() - prior.keys()
    require(added == spec['vias'].keys(), 'Unlogged copper')
    vias = []
    for t in new.GetTracks():
        if uid(t) not in added:
            continue
        require(isinstance(t, pcb.PCB_VIA) and t.GetIsFree() and t.GetNetname() == ANALOG
                and t.GetDrillValue() == 300000 and t.GetViaType() == pcb.VIATYPE_THROUGH
                and xy(t.GetPosition()) == tuple(spec['vias'][uid(t)])
                and all(t.GetWidth(i) == 600000 for i in current), 'Wrong via')
        vias.append(xy(t.GetPosition()))
    gaps = land_clearance(new, added)
    require(min(gaps.values()) > 0, 'Via intersects land')

    old_zones = {uid(z): z for z in old.Zones()}
    new_zones = {uid(z): z for z in new.Zones()}
    a, b = outlines(old), outlines(new)
    require(b.keys() - a.keys() == spec['zones'].keys() | spec['keepout_sources'].keys(),
            'Zone ledger differs from layout')

    def rules(z):
        return (z.GetDoNotAllowTracks(), z.GetDoNotAllowVias(), z.GetDoNotAllowPads(),
                z.GetDoNotAllowZoneFills(), z.GetDoNotAllowFootprints())

    def check_zone(key, original, layers):
        require(b[key][0] == a[original][0] and b[key][2:] == a[original][2:]
                and mask(new_zones[key], current) == layers
                and rules(new_zones[key]) == rules(old_zones[original]), f'Changed zone {key}')

    for k, z in old_zones.items():
        check_zone(k, k, translated(z))
    copied = Counter()
    for k, original in spec['keepout_sources'].items():
        layer = new_zones[k].GetLayer()
        require(layer in ADDED and old_zones[original].GetIsRuleArea(), 'Invalid keepout')
        check_zone(k, original, {layer})
        copied[original, layer] += 1
    require(copied == Counter((k, l) for k, z in old_zones.items()
                              if z.GetIsRuleArea() and mask(z, previous) == {pcb.In4_Cu}
                              for l in ADDED), 'Partial keepout coverage')
    areas = {}
    for k, row in spec['zones'].items():
        z = new_zones[k]
        rings = b[k][-1]
        require(z.GetZoneName() == row['name'] and z.GetNetname() == row['net']
                and mask(z, current) == {new.GetLayerID(row['layer'])}
                and z.GetLocalClearance() == 200000 and z.GetMinThickness() == 250000
                and z.GetAssignedPriority() == 7 and z.GetPadConnection() == pcb.ZONE_CONNECTION_FULL
                and not z.GetIsRuleArea() and z.GetFilledArea() > 0
                and Polygon(rings[0], rings[1:]).symmetric_difference(
                    Polygon(row['points'], row['reliefs'])).area < 1.e-6, f'Check pour {k}')
        areas[row['name']] = round(z.GetFilledArea()/1e12, 4)

    identities, parent_groups = pad_groups(old)
    final, groups = pad_groups(new)
    pads = {uid(p): p for p in new.GetPads()}
    require(identities.keys() == final.keys() and len(pads) == len(list(old.GetPads())), 'Pad count')
    for p in old.GetPads():
        k = uid(p)
        q = pads[k]
        require(translated(p) == mask(q, current) and p.GetNetname() == q.GetNetname()
                and p.GetPosition() == q.GetPosition() and p.GetNumber() == q.GetNumber()
                and p.GetSize() == q.GetSize() and p.GetDrillSize() == q.GetDrillSize()
                and p.GetAttribute() == q.GetAttribute() and p.GetShape() == q.GetShape(),
                f'Pad changed at {k}')
        if k in final:
            require(identities[k][:4] == final[k][:4] and groups[k] == groups[parent_groups[k]],
                    f'Pad group split at {k}')

    def count(links):
        return Counter(final[k][2] for k in set(links.values()))
    joins = count(parent_groups) - count(groups)
    require(joins == {DIGITAL: 1, ANALOG: 2}, 'Supply pad groups not joined')
    require(all(n == 1 for n in count(groups).values()), 'Open groups')
    for name in ['drc', 'reload']:
        require(not open_pairs(new, groups, candidate / (name + '.json')), f'{name} opens')
    return dict(parent_sha256=hashlib.sha256(paths[0].read_bytes()).hexdigest(),
                board_sha256=hashlib.sha256(paths[1].read_bytes()).hexdigest(),
                assigned_pads=len(final), unchanged_placements=len(placements(new)),
                original_tracks_and_vias_retained=len(prior), original_zones_retained=len(a),
                added_keepouts=sum(copied.values()), new_areas_mm2=areas, new_vias=len(vias),
                groups_before=len(set(parent_groups.values())), groups_after=len(set(groups.values())),
                joins_by_net=dict(joins), minimum_clearances=gaps, split_groups_affected_pads=[],
                matching_opens_after_reload=0)


if __name__ == '__main__':
    print(json.dumps(compare(*(Path(s) for s in sys.argv[1:])), indent=2))
