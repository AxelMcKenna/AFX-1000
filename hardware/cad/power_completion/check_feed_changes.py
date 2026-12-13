"""Check the P_J23 copper changes, transfer vias and displaced ground.

Run with parent and candidate directories. Requires the KiCad 10 pcbnew
bindings and Shapely 2. A center inside a filled region is a geometric
contact only. It does not establish surge or load current capability.
"""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Point, STRtree, get_parts, prepare

from check_feed_corridors import xy
from check_supply_planes import fill
from verify_routing import tracks, uid

NET = 'PWR_5V_DIG_SRC'
GROUND = 'PWR_AGND'


def outlines(board):
    result = {}
    for z in board.Zones():
        poly = z.Outline()
        def ring(chain):
            return [xy(p) for p in chain.CPoints()]

        rings = []
        for i in range(poly.OutlineCount()):
            rings.append(ring(poly.COutline(i)))
            rings.extend(ring(poly.CHole(i, j)) for j in range(poly.HoleCount(i)))
        result[uid(z)] = (z.GetNetname(), z.GetLayerSet().FmtHex(), z.GetZoneName(),
                          z.GetAssignedPriority(), z.GetLocalClearance(), z.GetMinThickness(),
                          z.GetPadConnection(), z.GetIsRuleArea(), rings)
    return result


def verify(parent, candidate):
    paths = [d / 'power_protection.kicad_pcb' for d in (parent, candidate)]
    old, new = [pcb.LoadBoard(str(path.resolve())) for path in paths]
    log = json.loads((candidate / 'local23.json').read_text())
    prior, current = tracks(old), tracks(new)
    if any(current.get(k) != value for k, value in prior.items()):
        raise ValueError('Inherited tracks or vias changed')
    vias = [t for t in new.GetTracks() if uid(t) not in prior]
    positions = [tuple(p) for p in log['src'] + log['sink']]
    if len(positions) != len(set(positions)) or len(vias) != len(positions):
        raise ValueError('Added item count differs from ledger')
    for t in vias:
        if (not isinstance(t, pcb.PCB_VIA) or t.GetViaType() != pcb.VIATYPE_THROUGH
                or not t.GetIsFree() or t.GetNetname() != NET or t.GetDrillValue() != 300000
                or t.GetWidth(pcb.F_Cu) != 600000 or t.GetWidth(pcb.In4_Cu) != 600000):
            raise ValueError('Unexpected added copper or via net')
        positions.remove(xy(t.GetPosition()))

    before, after = outlines(old), outlines(new)
    if any(after.get(k) != value for k, value in before.items()):
        raise ValueError('Inherited zone changed')
    added = [z for z in new.Zones() if uid(z) not in before]
    names = {f'Local 5V digital {key}': spec for key, spec in log['zones'].items()}
    areas = {}
    for z in added:
        name = z.GetZoneName()
        layer, priority, points = names.pop(name)
        if (not z.IsOnLayer(new.GetLayerID(layer)) or len(list(z.GetLayerSet().Seq())) != 1
                or z.GetNetname() != NET or z.GetAssignedPriority() != priority
                or z.GetLocalClearance() != 200000 or z.GetMinThickness() != 250000
                or z.GetPadConnection() != pcb.ZONE_CONNECTION_FULL or z.GetIsRuleArea()
                or after[uid(z)][-1] != [[tuple(p) for p in points]] or z.GetFilledArea() <= 0):
            raise ValueError(f'Wrong fill settings or shape for {name}')
        areas[name] = round(z.GetFilledArea()/1e12, 4)
    if names:
        raise ValueError('Missing zones')
    for layer in (pcb.F_Cu, pcb.In4_Cu):
        copper = fill(new, NET, layer)
        for t in vias:
            if not copper.covers(Point(xy(t.GetPosition()))):
                raise ValueError(f'Transfer via misses {new.GetLayerName(layer)} at {xy(t.GetPosition())}')
    ground_vias = [xy(t.GetPosition()) for t in old.GetTracks()
                   if isinstance(t, pcb.PCB_VIA) and t.GetNetname() == GROUND]
    layers = {}
    replacements = {site: {} for site in ground_vias}
    for layer in new.GetEnabledLayers().CuStack():
        if not any(z.GetNetname() == GROUND and z.IsOnLayer(layer) for z in old.Zones()):
            continue
        label = new.GetLayerName(layer)
        a, b = [fill(board, GROUND, layer) for board in (old, new)]
        prepare(a)
        prepare(b)
        lost = []
        for site in ground_vias:
            point = Point(site)
            if a.covers(point) and not b.covers(point):
                lost.append(site)
        # A center can still sit in a small isolated patch after a new pour.
        trees = [STRtree(get_parts(plane)) for plane in (a, b)]
        groups = {}
        for site in sorted(ground_vias):
            first, last = [tree.query(Point(site), predicate='covered_by') for tree in trees]
            if len(last):
                replacements[site][label] = int(last[0])
            if len(first) and len(last):
                groups.setdefault(first[0], {}).setdefault(last[0], []).append(site)
        partitions = []
        for group in groups.values():
            if len(group) > 1:
                clusters = sorted(group.values(), key=lambda sites: (-len(sites), sites))
                partitions.append(dict(largest_count=len(clusters[0]),
                                       separated_centers_mm=clusters[1:]))
        layers[label] = dict(change_mm2=round(b.area-a.area, 4), lost_centers_mm=sorted(lost),
                             split_via_groups=partitions)
    displaced = {p for row in layers.values() for p in row['lost_centers_mm']}
    for row in layers.values():
        for partition in row['split_via_groups']:
            for cluster in partition['separated_centers_mm']:
                displaced.update(cluster)
    def backup(site):
        sizes = {}
        for layer, group in replacements[site].items():
            sizes[layer] = sum(x.get(layer) == group for x in replacements.values())
        return sizes
    return dict(parent_sha256=hashlib.sha256(paths[0].read_bytes()).hexdigest(),
                board_sha256=hashlib.sha256(paths[1].read_bytes()).hexdigest(),
                unchanged_zones=len(before), unchanged_tracks_and_vias=len(prior),
                new_fill_mm2=areas, verified_transfer_vias=len(vias),
                ground_layers=layers, remaining_ground_fills=[
                    dict(position_mm=p, ground_via_count_per_fill=backup(p)) for p in sorted(displaced)])


if __name__ == '__main__':
    print(json.dumps(verify(*(Path(arg) for arg in sys.argv[1:])), indent=2))
