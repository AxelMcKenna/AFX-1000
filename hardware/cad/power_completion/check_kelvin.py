"""Verify LT3045 sense routing after refill, including same-net copper.

Run with the mount-clearance-01 and kelvin-01 directories and KiCad 10.
KiCad's DRC alone cannot detect a power connection along the sense path.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Point, LineString, union_all

from check_feed_corridors import xy, pad_shape, polygons
from check_mount_layout import check_fills
from check_supply_revision import ANALOG, require
from check_supply_planes import fill
from verify_routing import placements, tracks, pad_groups, uid

SOURCE = (233.451572, 141.835148)
SINK = (229.150741, 139.200343)
GROUND = 'PWR_AGND'


def inspect(board):
    """Walk the exact path and reject extra branches, including planes."""
    layers = list(board.GetEnabledLayers().CuStack())
    path = {
        pcb.F_Cu: [(232.45, 141.5), (233.116424, 141.5), SOURCE],
        pcb.In3_Cu: [SOURCE, (230.65, 139.05), (229.301084, 139.05), SINK],
        pcb.B_Cu: [SINK, (229.150741, 138.195)],
    }
    sense = {l: [] for l in layers}
    other = {l: [] for l in layers}
    pending = {(l, frozenset((a, b))) for l, pts in path.items() for a, b in zip(pts, pts[1:])}
    barrels = set()
    for obj in board.GetTracks():
        if obj.GetNetname() != ANALOG:
            continue
        a, b = xy(obj.GetStart()), xy(obj.GetEnd())
        if isinstance(obj, pcb.PCB_VIA):
            is_sense = a in (SOURCE, SINK)
            if is_sense:
                require(obj.GetViaType() == pcb.VIATYPE_THROUGH, 'Sense barrel span')
                barrels.add(a)
            for l in layers:
                (sense if is_sense else other)[l].append(Point(a).buffer(obj.GetWidth(l)/2e6))
        else:
            l = obj.GetLayer()
            key = (l, frozenset((a, b)))
            bucket = other
            if key in pending:
                pending.remove(key)
                bucket = sense
            bucket[l].append(LineString([a, b]).buffer(obj.GetWidth()/2e6))
    require(not pending and len(barrels) == 2, 'Broken sense chain')
    landings = set()
    for pad in board.GetPads():
        if pad.GetNetname() != ANALOG:
            continue
        ref = pad.GetParentFootprint().GetReference(), pad.GetNumber()
        if ref == ('P_C254', '1'):
            landings.add(ref)
            require(pad_shape(pad).contains(Point(path[pcb.B_Cu][-1])), 'Missing COUT landing')
            continue
        if ref == ('P_U22', '9'):
            landings.add(ref)
            require(pad_shape(pad).contains(Point(path[pcb.F_Cu][0])), 'Missing OUTS landing')
            sense[pcb.F_Cu].append(pad_shape(pad))
            continue
        for l in layers:
            if pad.IsOnLayer(l):
                other[l].append(pad_shape(pad))
    require(len(landings) == 2, 'Missing OUTS or COUT pad')
    for z in board.Zones():
        if z.GetNetname() == ANALOG and not z.GetIsRuleArea():
            for l in layers:
                if z.IsOnLayer(l):
                    other[l].extend(polygons(z.GetFilledPolysList(l)))
    gaps = {board.GetLayerName(l): round(union_all(sense[l]).distance(union_all(other[l])), 6)
            for l in layers if other[l]}
    require(len(gaps) == 10 and min(gaps.values()) >= .20, 'OUTS isolation below 0.20 mm before COUT')
    ground = LineString([(230, 145), (230.25836, 139.71746)])
    planes = [board.GetLayerName(l) for l in (pcb.In1_Cu, pcb.In8_Cu)
              if fill(board, GROUND, l).covers(ground)]
    require(len(planes) == 2, 'Review CSET to COUT ground reference')
    return dict(sense_xy_mm={board.GetLayerName(l): pts for l, pts in path.items()},
                planar_length_mm=round(sum(LineString(p).length for p in path.values()), 5),
                gap_to_other_feed_copper_mm=gaps, uninterrupted_ground_layers=planes)


def compare(parent, candidate):
    paths = [d / 'power_protection.kicad_pcb' for d in (parent, candidate)]
    old, new = [pcb.LoadBoard(str(p.resolve())) for p in paths]
    require(placements(old) == placements(new), 'Placement change')
    pins, groups = pad_groups(old)
    require((pins, groups) == pad_groups(new), 'Connectivity change')
    a, b = tracks(old), tracks(new)
    log = json.loads((candidate / 'kelvin.json').read_text())
    require(set(b) - set(a) == set(log), 'Unlogged new copper')
    changed = [k for k in a.keys() & b.keys() if a[k] != b[k]]
    require(len(changed) == 2 and all(a[k][1:] == b[k][1:] and b[k][-1] for k in changed),
            'Only the SET and OUTS via assignments can change')
    require(all(not a[k][-1] for k in a.keys() - b.keys()), 'Removed hole')
    require(not any(b[k][-1] for k in log), 'Unexpected new via')
    setting = '/P_power_supply/P03_ANA_SET'
    require({(a[k][0], b[k][0]) for k in changed} == {(GROUND, setting), (setting, ANALOG)},
            'Unexpected barrel assignment')
    fills, _ = check_fills(old, new, {})
    require(not any(row['splits'] for row in fills), 'Split fill')
    lost = [(row['layer'], row['net'], tuple(pos)) for row in fills for _, pos in row['lost']]
    require(lost == [('F.Cu', ANALOG, SINK)], 'Only the COUT sense via should lose feed contact')
    return dict(parent_sha256=sha256(paths[0].read_bytes()).hexdigest(),
                board_sha256=sha256(paths[1].read_bytes()).hexdigest(),
                assigned_pads=len(pins), physical_groups=len(set(groups.values())),
                through_vias=sum(bool(t[-1]) for t in b.values()),
                changed_barrels={k: [a[k][0], b[k][0]] for k in sorted(changed)},
                removed_tracks=len(a.keys() - b.keys()), added_tracks=len(log),
                fills=fills, **inspect(new))


if __name__ == '__main__':
    print(json.dumps(compare(*(Path(p) for p in sys.argv[1:])), indent=2))
