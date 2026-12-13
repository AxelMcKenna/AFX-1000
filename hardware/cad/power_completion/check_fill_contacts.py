"""Look for separated contacts on individual non-ground supply fills.

Usage: python check_fill_contacts.py PARENT_DIRECTORY CANDIDATE_DIRECTORY
Counts fixed pads, vias and unchanged trace endpoints inside each filled
polygon. Parallel tracks and other layers can mask a cut in a single pour.
"""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Point, STRtree

from check_supply_planes import fill
from verify_routing import uid


REGULATOR_VIAS = ((46.14, 118.62), (47.96, 117.45))


def regulator_path(board):
    """Test whether one inset In4 fill still reaches both via lands."""
    net = 'PWR_V5_REG_SRC'
    lands = {}
    for item in board.GetTracks():
        if not isinstance(item, pcb.PCB_VIA) or item.GetNetname() != net:
            continue
        center = tuple(v / 1e6 for v in item.GetPosition())
        if center in REGULATOR_VIAS:
            lands[center] = Point(center).buffer(item.GetWidth(pcb.In4_Cu) / 2e6)
    if len(lands) != 2:
        raise ValueError('Expected the two regulated 5 V vias on In4.Cu')
    copper = fill(board, net, pcb.In4_Cu)
    checks = {}
    # One center sits close to the fill boundary. Probe contact with the
    # actual land diameter instead of requiring both centers inside each inset.
    for inset in (0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.275, 0.30):
        region = copper.buffer(-inset) if inset else copper
        checks[f'{inset:.3f}'] = any(
            all(part.intersects(land) for land in lands.values())
            for part in getattr(region, 'geoms', [region]))
    return checks


def survey(directory):
    path = directory / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path.resolve()))
    layers = list(board.GetEnabledLayers().CuStack())
    pairs = {(z.GetNetname(), layer) for z in board.Zones() for layer in layers
             if z.IsOnLayer(layer) and not z.GetIsRuleArea()
             and z.GetNetname() not in ('', 'PWR_AGND')
             and z.GetFilledPolysList(layer).OutlineCount()}
    contacts = defaultdict(dict)
    for x in [*board.GetPads(), *board.GetTracks()]:
        net = x.GetNetname()
        if isinstance(x, pcb.PAD):
            label = x.GetParentFootprint().GetReference() + '.' + x.GetNumber()
            positions = [(label, x.GetPosition())]
        elif isinstance(x, pcb.PCB_VIA):
            positions = [('via', x.GetPosition())]
        else:
            positions = [('start', x.GetStart()), ('end', x.GetEnd())]
        for layer in layers:
            if (net, layer) in pairs and x.IsOnLayer(layer):
                for label, p in positions:
                    key = (label, p.x / 1e6, p.y / 1e6, uid(x))
                    contacts[net, layer][key] = Point(key[1:3])
    islands = {}
    digital = {}
    for net, layer in sorted(pairs):
        polygon = fill(board, net, layer)
        if net == 'PWR_5V_DIG' and layer == pcb.B_Cu:
            pads = ('E_J4.1', 'E_C24.1')
            probe = [p for key, p in contacts[net, layer].items() if key[0] in pads]
            if len(probe) != 2:
                raise ValueError('Expected two digital output pad centers')
            for inset in (0, 0.05, 0.10, 0.15, 0.20, 0.25):
                region = polygon.buffer(-inset) if inset else polygon
                digital[f'{inset:.2f}'] = any(
                    all(part.covers(point) for point in probe)
                    for part in getattr(region, 'geoms', [region]))
        tree = STRtree(list(getattr(polygon, 'geoms', [polygon])))
        lookup = {}
        for key, point in contacts[net, layer].items():
            matches = tree.query(point, predicate='covered_by')
            lookup[key] = int(matches[0]) if len(matches) else None
        islands[net, board.GetLayerName(layer)] = lookup
    if not digital:
        raise ValueError('Missing B.Cu digital output fill')
    return hashlib.sha256(path.read_bytes()).hexdigest(), islands, digital, regulator_path(board)


def compare(parent, candidate):
    a, old, before, old_reg = survey(parent)
    b, new, after, new_reg = survey(candidate)
    rows = []
    for pair, prior in old.items():
        net, layer = pair
        current = new.get(pair, {})
        groups = defaultdict(lambda: defaultdict(list))
        for key in sorted(prior.keys() & current.keys()):
            if prior[key] is not None:
                groups[prior[key]][current[key]].append(key)
        losses = [keys for members in groups.values() for region, keys in members.items()
                  if region is None]
        split = [[keys for region, keys in members.items() if region is not None]
                 for members in groups.values() if len(set(members) - {None}) > 1]
        rows.append(dict(net=net, layer=layer, common_contacts=sum(
            len(keys) for members in groups.values() for keys in members.values()),
            missing_fill=pair not in new, disconnected_groups=split, lost_contacts=losses))
    return dict(parent_sha256=a, board_sha256=b, contact_key=['label', 'x_mm', 'y_mm', 'uuid'],
                digital_output=dict(net='PWR_5V_DIG', layer='B.Cu', pads=['E_J4.1', 'E_C24.1'],
                                    parent_at_inset_mm=before, candidate_at_inset_mm=after,
                                    lost_insets_mm=[k for k in before if before[k] and not after[k]]),
                regulator_in4=dict(net='PWR_V5_REG_SRC', via_centers_mm=REGULATOR_VIAS,
                                    parent_land_contact=old_reg, candidate_land_contact=new_reg,
                                    lost_insets_mm=[k for k in old_reg if old_reg[k] and not new_reg[k]]),
                affected_pairs=sum(bool(row['missing_fill'] or row['disconnected_groups']
                                        or row['lost_contacts']) for row in rows), surveys=rows)


if __name__ == '__main__':
    report = compare(*(Path(d) for d in sys.argv[1:]))
    print(json.dumps(report, indent=2))
    if report['affected_pairs'] or report['digital_output']['lost_insets_mm']:
        raise SystemExit(1)
