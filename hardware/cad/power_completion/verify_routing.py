"""Compare a power-board revision to a native KiCad checkpoint.

Usage: python verify_routing.py PARENT_DIRECTORY CANDIDATE_DIRECTORY
Requires the KiCad 10 pcbnew bindings and Shapely 2. Run after saving filled
zones. This checks physical connectivity independently of the ratsnest count.
The detour log covers continuous same-layer replacements. Changes to the
MCAP leads and parts have their own checks. Logged ground via moves must
retain the same pad, trace width, hole geometry and ground plane contacts.
"""

import hashlib
import json
import sys
from collections import Counter, defaultdict
from math import dist
from pathlib import Path

import pcbnew as pcb
from shapely import Point, Polygon, STRtree


def uid(item):
    return item.m_Uuid.AsString()


def tracks(board):
    result = {}
    for item in board.GetTracks():
        via = isinstance(item, pcb.PCB_VIA)
        result[uid(item)] = (
            item.GetNetname(), tuple(item.GetStart()), tuple(item.GetEnd()),
            item.GetLayer(), item.GetWidth(pcb.F_Cu) if via else item.GetWidth(),
            item.GetDrillValue() if via else None,
        )
    return result


def pad_groups(board):
    pads = {uid(p): p for p in board.GetPads() if p.GetNetname()}
    identity = {
        key: (p.GetParentFootprint().GetReference(), p.GetNumber(),
              p.GetNetname(), tuple(p.GetPosition()), p.GetLayerSet().FmtHex())
        for key, p in pads.items()
    }
    conn = board.GetConnectivity()
    groups = {}
    for key, pad in pads.items():
        if key in groups:
            continue
        group = {key}
        for item in conn.GetConnectedItems(pad):
            pin = uid(item)
            if pin in pads and pads[pin].GetNetname() == pad.GetNetname():
                group.add(pin)
        anchor = min(group)
        for pin in group:
            if groups.setdefault(pin, anchor) != anchor:
                raise ValueError(f"Inconsistent physical group for {identity[pin]}")
    return identity, groups


def open_pairs(board, groups, report):
    """Resolve either end of each ratsline to a connected set of pads.

    KiCad can select a different copper item on the same island after reload.
    Require the same physical pairs, including multiplicities.
    """
    items = {uid(o): o for o in [*board.GetPads(), *board.GetTracks(), *board.Zones()]}
    conn = board.GetConnectivity()

    def endpoint(entry):
        item = items[entry['uuid']]
        net = item.GetNetname()
        anchors = {groups[uid(o)] for o in conn.GetConnectedItems(item)
                   if o.GetNetname() == net and uid(o) in groups}
        if len(anchors) != 1:
            raise ValueError(f"Ambiguous physical group for {entry}")
        return net, anchors.pop()

    data = json.loads(report.read_text())
    if (data['source'] != 'power_protection.kicad_pcb' or data['ignored_checks']
            or set(data['included_severities']) != {'error', 'warning', 'exclusion'}
            or data['violations'] or data['schematic_parity']):
        raise ValueError(f"Unexpected DRC settings or findings in {report}")
    pairs = Counter()
    for issue in data['unconnected_items']:
        a, b = sorted(map(endpoint, issue['items']))
        if a[0] != b[0] or a == b:
            raise ValueError(f"Inconsistent open connection in {report}: {issue}")
        pairs[a, b] += 1
    return pairs


def open_pad_groups(pins, groups, remaining):
    """List the actual disconnected pin sets, even when a DRC endpoint is a zone."""
    by_net = defaultdict(lambda: defaultdict(list))
    for key, (ref, pin, net, _, _) in pins.items():
        if net in remaining:
            by_net[net][groups[key]].append(f'{ref}.{pin}')
    return {
        net: sorted((sorted(pads) for pads in islands.values()), key=lambda p: (len(p), p))
        for net, islands in sorted(by_net.items())
    }


def land_clearance(board, added):
    # Include stencil-only lands. Expand conservatively to account for
    # positive mask / paste overrides and round pad polygon approximation.
    lands = []
    for pad in board.GetPads():
        if pad.GetAttribute() != pcb.PAD_ATTRIB_SMD:
            continue
        for layer, mask, paste in ((pcb.F_Cu, pcb.F_Mask, pcb.F_Paste),
                                   (pcb.B_Cu, pcb.B_Mask, pcb.B_Paste)):
            if not any(pad.IsOnLayer(x) for x in (layer, mask, paste)):
                continue
            margin = max(0, pad.GetSolderMaskExpansion(layer),
                         *pad.GetSolderPasteMargin(layer))
            poly = pcb.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(poly, layer, margin, 2000, pcb.ERROR_OUTSIDE)
            for i in range(poly.OutlineCount()):
                lands.append(Polygon([tuple(p) for p in poly.Outline(i).CPoints()]))
    tree = STRtree(lands)
    gaps = []
    for via in board.GetTracks():
        if uid(via) not in added or not isinstance(via, pcb.PCB_VIA):
            continue
        center = Point(*via.GetPosition())
        distance = lands[tree.nearest(center)].distance(center)
        gaps.append((distance - via.GetWidth(pcb.F_Cu) / 2,
                     distance - via.GetDrillValue() / 2))
    if not gaps:
        return {}
    return dict(zip(('via_copper_to_land_mm', 'via_drill_to_land_mm'),
                    [round(min(values) / 1e6, 5) for values in zip(*gaps)]))


def placements(board):
    return {
        uid(f): (f.GetReference(), tuple(f.GetPosition()), f.GetOrientationDegrees(), f.GetLayer())
        for f in board.GetFootprints()
    }


def route_summary(board, updated, added):
    by_net = {}
    for key in sorted(added):
        net, start, end, layer, width, drill = updated[key]
        row = by_net.setdefault(net, {'length_mm': 0, 'through_vias': 0, 'layers': set(),
                                      'widths_mm': set()})
        if drill is None:
            row['length_mm'] += dist(start, end) / 1e6
            row['layers'].add(board.GetLayerName(layer))
            row['widths_mm'].add(width / 1e6)
        else:
            row['through_vias'] += 1
    for row in by_net.values():
        row['layers'] = sorted(row['layers'])
        row['widths_mm'] = sorted(row['widths_mm'])
        row['length_mm'] = round(row['length_mm'], 4)
    return dict(sorted(by_net.items(), key=lambda x: -x[1]['length_mm']))


def ground_moves(old, new, candidate):
    """Check documented single-track ground returns from the same pad to a through via."""
    path = candidate / 'ground-vias.json'
    if not path.is_file():
        return {}
    boards = (old, new)
    items = [{uid(t): t for t in board.GetTracks()} for board in boards]
    moves = {}
    used = set()
    for row in json.loads(path.read_text()):
        segment, via = row['segment'], row['via']
        # Earlier records all describe front-side returns.
        side = {'F.Cu': pcb.F_Cu, 'B.Cu': pcb.B_Cu}[row.get('side', 'F.Cu')]
        adjacent = 'In1.Cu' if side == pcb.F_Cu else 'In6.Cu'
        if segment == via or {segment, via} & used:
            raise ValueError('Repeated ground return')
        used.update((segment, via))
        previous = None
        for board, tracks_by_id in zip(boards, items):
            trace, hole = tracks_by_id[segment], tracks_by_id[via]
            pos = hole.GetPosition()
            if (not isinstance(hole, pcb.PCB_VIA) or hole.GetViaType() != pcb.VIATYPE_THROUGH
                    or hole.TopLayer() != pcb.F_Cu or hole.BottomLayer() != pcb.B_Cu
                    or trace.GetClass() != 'PCB_TRACK' or trace.GetLayer() != side
                    or trace.GetNetname() != 'PWR_AGND' or hole.GetNetname() != 'PWR_AGND'
                    or trace.GetStart() == pos or trace.GetEnd() != pos):
                raise ValueError(f'Invalid ground trace and via pair {via}')
            starts = [pad for pad in board.GetPads() if pad.IsOnLayer(side)
                      and pad.HitTest(trace.GetStart()) and pad.GetNetname() == 'PWR_AGND']
            if len(starts) != 1:
                raise ValueError(f'Unresolved ground pad for {segment}')
            pad = starts[0]
            spec = (uid(pad), trace.GetWidth(), hole.GetWidth(pcb.F_Cu), hole.GetDrillValue())
            planes = {board.GetLayerName(layer) for layer in (pcb.In1_Cu, pcb.In6_Cu)
                      for zone in board.Zones() if zone.GetNetname() == 'PWR_AGND'
                      and zone.IsOnLayer(layer) and zone.GetFilledPolysList(layer).Contains(pos)}
            if adjacent not in planes:
                raise ValueError(f'Ground via {via} misses the {adjacent} plane')
            if previous is not None and (previous != spec or not old_planes <= planes):
                raise ValueError(f'Changed pad, dimensions or ground contacts on {via}')
            if previous is None:
                previous, old_planes = spec, planes
                origin = tuple(pos)
        for actual, field in [(pos, 'position_mm'), (trace.GetStart(), 'start_mm')]:
            if tuple(actual) != tuple(round(v * 1e6) for v in row[field]):
                raise ValueError(f'Wrong {field} for {via}')
        moves[via] = {
            'pad': f'{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}',
            'segment': segment, 'from_mm': [x / 1e6 for x in origin],
            'to_mm': row['position_mm'], 'reference_layers': sorted(planes),
        }
    return moves


def fan_return(boards, candidate, original, updated):
    """Verify the through via and both branches of the fan logic supply."""
    path = candidate / 'fan-via.json'
    if not path.is_file():
        return {}
    move = json.loads(path.read_text())
    via, bridge = move['via'], move['bridge']
    net = '/F_fan_health_protection/V3V3'
    positions = [(54250000, 171000000), (54250000, 171550000)]
    for board, table, position in zip(boards, (original, updated), positions):
        item = next(t for t in board.GetTracks() if uid(t) == via)
        if (not isinstance(item, pcb.PCB_VIA) or item.GetViaType() != pcb.VIATYPE_THROUGH
                or item.TopLayer() != pcb.F_Cu or item.BottomLayer() != pcb.B_Cu
                or table[via] != (net, position, position, pcb.F_Cu, 600000, 300000)):
            raise ValueError('Unexpected fan logic supply via geometry')
        front = [t for t in table.values() if t[0] == net and t[3:] == (pcb.F_Cu, 400000, None)
                 and position in t[1:3]]
        if len(front) != 2:
            raise ValueError('Expected both front supply traces at the fan via')
        outer = {p for t in front for p in t[1:3] if p != position}
        if outer != {(55170000, 170595000), (53775000, 171475000)}:
            raise ValueError('Front supply termini changed')
    if bridge in original or updated[bridge] != (net, *positions, pcb.B_Cu, 400000, None):
        raise ValueError('Missing back layer link to the original supply junction')
    branches = [t for t in updated.values() if t[0] == net and t[3] == pcb.B_Cu and
                t[-1] is None and positions[0] in t[1:3]]
    if len(branches) != 4:
        raise ValueError('Incomplete back layer supply junction')
    return {via: {'bridge': bridge, 'from_mm': [54.25, 171.0], 'to_mm': [54.25, 171.55]}}


def timing_lands(cap, side, signal, return_net):
    ref = cap.GetReference()
    pads = sorted(cap.Pads(), key=lambda pad: pad.GetNumber())
    if (cap.GetLayer() != side or len(pads) != 2 or
            [pad.GetNumber() for pad in pads] != ['1', '2'] or
            [pad.GetNetname() for pad in pads] != [signal, return_net]):
        raise ValueError(f'Wrong pads or layer for {ref}')
    xy = [x / 1e6 for x in cap.GetPosition()]
    angle = cap.GetOrientationDegrees() % 360
    faces = ((pcb.F_Cu, pcb.F_Paste, pcb.F_Mask) if side == pcb.F_Cu
             else (pcb.B_Cu, pcb.B_Paste, pcb.B_Mask))
    for pad in pads:
        if (pad.GetAttribute() != pcb.PAD_ATTRIB_SMD or
                tuple(pad.GetSize()) != (1150000, 1800000) or
                pad.GetShape() != pcb.PAD_SHAPE_RECT or
                set(pad.GetLayerSet().Seq()) != set(faces) or
                pad.GetOrientationDegrees() % 180 != angle % 180):
            raise ValueError(f'Changed land pattern on {ref}')
    axis = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[angle]
    if [tuple(pad.GetPosition()) for pad in pads] != [
            tuple(c + dx * a for c, a in zip(cap.GetPosition(), axis))
            for dx in (-1500000, 1500000)]:
        raise ValueError(f'Changed land spacing or rotation on {ref}')
    return pads, xy, angle


def reset_move(old, new, candidate, original, updated):
    """Check all branches of the reset via moved for the bias CT trace."""
    path = candidate / 'bias-timing.json'
    if not path.is_file():
        return set()
    row = json.loads(path.read_text())
    key = row['reset_via']
    net = '/N_negative_startup_protection/N19_BIAS_RESET_N'
    branches = set(row['reset_segments'])
    positions = ((326913500, 137000000), (326930000, 136420000))
    expected = {(pcb.F_Cu, 200000), (pcb.In2_Cu, 240000), (pcb.B_Cu, 200000)}
    for board, table, point in zip((old, new), (original, updated), positions):
        via = next(t for t in board.GetTracks() if uid(t) == key)
        if (not isinstance(via, pcb.PCB_VIA) or via.GetViaType() != pcb.VIATYPE_THROUGH
                or via.TopLayer() != pcb.F_Cu or via.BottomLayer() != pcb.B_Cu
                or table[key] != (net, point, point, pcb.F_Cu, 600000, 300000)):
            raise ValueError('Changed reset via geometry')
        attached = {k for k, t in table.items() if t[0] == net and t[-1] is None and point in t[1:3]}
        if branches != attached or len(attached) != 3 or {table[k][3:5] for k in attached} != expected:
            raise ValueError('Missing reset via connection')
    for k in branches:
        if tuple(positions[1] if value == positions[0] else value for value in original[k]) != updated[k]:
            raise ValueError('Reset branch changed away from the via')
    return branches | {key}


def floating_timing(old, new, candidate, original, updated, bias=False):
    """Check the floating CT return and the bridge replacing its second pad."""
    path = candidate / ('bias-timing.json' if bias else 'vin-timing.json')
    if not path.is_file():
        return {}
    row = json.loads(path.read_text())
    ref, pin_ref, suffix = (('N_C10', 'N_U20', 'N19_BIAS_CT') if bias else
                            ('N_C8', 'N_U21', 'N19_VIN_VALID_CT'))
    net = '/N_negative_startup_protection/' + suffix
    rail = 'PWR_N19_SOURCE'
    if row['ref'] != ref:
        raise ValueError('Wrong input timing capacitor')
    via = row['source_via']
    if original[via] != updated[via] or updated[via][0] != rail or updated[via][-1] is None:
        raise ValueError('Input timing return via changed')
    landing = updated[via][1]
    branches = row['source_branches']
    junction = ((298300000, 170000000), (298700000, 170000000))
    if bias:
        junction = ((292500000, 169300000), (293500000, 169700000))
    if len(branches) != 2 or len(set(branches)) != 2:
        raise ValueError('Missing source branches')
    for key, point in zip(branches, junction):
        if (updated[key] != original[key] or updated[key][0] != rail
                or point not in updated[key][1:3]
                or updated[key][3:] != (pcb.B_Cu, 650000, None)):
            raise ValueError(f'Changed source branch at old {ref} location')
    if (row['bridge'] in original or
            updated[row['bridge']] != (rail, *junction, pcb.B_Cu, 650000, None)):
        raise ValueError(f'{ref} pad 2 replacement missing')
    prev = None
    result = {'source_via': via, 'bridge': row['bridge'], 'return_segment': row['return_segment']}
    for board, side, label in ((old, pcb.B_Cu, 'before'), (new, pcb.F_Cu, 'after')):
        cap = board.FindFootprintByReference(ref)
        pads, xy, angle = timing_lands(cap, side, net, rail)
        spec = (uid(cap), cap.GetValue(), cap.GetFPIDAsString(), [uid(p) for p in pads])
        if board is old:
            prev = spec
            if not all(pads[1].HitTest(pcb.VECTOR2I(*pt)) for pt in junction):
                raise ValueError(f'Original source branches miss old {ref} pad')
        else:
            if spec != prev or xy != row['xy'] or angle != row['angle']:
                raise ValueError(f'Wrong {ref} part, position or angle')
            lead = row['return_segment']
            expected = (rail, tuple(pads[1].GetPosition()), landing, pcb.F_Cu, 250000, None)
            if lead in original or updated[lead] != expected:
                raise ValueError(f'{ref} return misses source via')
        pin = board.FindFootprintByReference(pin_ref).FindPadByNumber('5')
        if pin is None or pin.GetNetname() != net:
            raise ValueError('Wrong floating timing source')
        result[label] = dict(center_mm=xy, angle_deg=angle, layer=board.GetLayerName(side),
                             pin_distance_mm=round(dist(tuple(pads[0].GetPosition()),
                                                        tuple(pin.GetPosition())) / 1e6, 5))
    return result


def timing_moves(old, new, candidate):
    """Validate two explicitly logged front-to-back timing capacitor moves."""
    path = candidate / 'timing-moves.json'
    if not path.is_file():
        return {}
    entries = json.loads(path.read_text())
    expected = {'N_C92': ('N_U52', 'N19_START_CT'), 'N_C95': ('N_U54', 'N12_START_CT')}
    if len(entries) != len(expected) or {r['ref'] for r in entries} != set(expected):
        raise ValueError('Expected only the two startup timing capacitors')
    result = {}
    for row in entries:
        ref = row['ref']
        controller, suffix = expected[ref]
        signal = '/N_negative_startup_protection/' + suffix
        record = {'segment': row['segment'], 'ref': ref, 'pin': controller + '.5'}
        prev = None
        for board, side, label in [(old, pcb.F_Cu, 'before'), (new, pcb.B_Cu, 'after')]:
            cap = board.FindFootprintByReference(ref)
            pads, xy, angle = timing_lands(cap, side, signal, 'PWR_AGND')
            if board is new and (xy != row['xy'] or angle != row['angle'] % 360):
                raise ValueError(f'Wrong location for {ref}')
            items = {uid(t): t for t in board.GetTracks()}
            via, segment = items[row['via']], items[row['segment']]
            if (not isinstance(via, pcb.PCB_VIA) or via.GetViaType() != pcb.VIATYPE_THROUGH
                    or via.TopLayer() != pcb.F_Cu or via.BottomLayer() != pcb.B_Cu
                    or via.GetNetname() != 'PWR_AGND' or segment.GetNetname() != 'PWR_AGND'
                    or segment.GetClass() != 'PCB_TRACK' or segment.GetLayer() != side
                    or segment.GetStart() != pads[1].GetPosition() or segment.GetEnd() != via.GetPosition()):
                raise ValueError(f'Incorrect ground return on {ref}')
            spec = (uid(cap), cap.GetValue(), cap.GetFPIDAsString(), [uid(p) for p in pads],
                    via.GetWidth(pcb.F_Cu), via.GetDrillValue(), segment.GetWidth())
            if prev is not None and spec != prev:
                raise ValueError(f'Changed part or return geometry on {ref}')
            prev = spec
            planes = sorted({board.GetLayerName(layer) for layer in (pcb.In1_Cu, pcb.In6_Cu)
                             for z in board.Zones() if z.IsOnLayer(layer)
                             and z.GetNetname() == 'PWR_AGND'
                             and z.GetFilledPolysList(layer).Contains(via.GetPosition())})
            if board is new and 'In6.Cu' not in planes:
                raise ValueError(f'Missing adjacent ground plane at {ref}')
            src = board.FindFootprintByReference(controller).FindPadByNumber('5')
            if src.GetNetname() != signal:
                raise ValueError('Unexpected CT source pad')
            record[label] = dict(layer=board.GetLayerName(side), center_mm=xy, angle_deg=angle,
                                 pin_distance_mm=round(dist(tuple(pads[0].GetPosition()),
                                                            tuple(src.GetPosition())) / 1e6, 5),
                                 return_mm=round(segment.GetLength() / 1e6, 5),
                                 reference_layers=planes)
        result[row['via']] = record
    return result


def moved_ids(moves):
    return set(moves) | {m['segment'] for m in moves.values()}


# Record names, terminating layers and dimensions in KiCad internal units.
# Widths are uniform unless a tuple specifies the width for each terminating layer.
CONTROL_VIAS = {
    '/M_rail_monitor/5V_DIG_UV_OK': ('5v-dig-uv-ok', (pcb.B_Cu, pcb.In4_Cu), 600000, 200000),
    '/M_rail_monitor/NBIAS_L_OV_OK': ('nbias-l-ov-ok', (pcb.F_Cu, pcb.In4_Cu), 600000, 200000),
    'PWR_5V_DIG': ('pwr-5v-dig', (pcb.B_Cu, pcb.In3_Cu), 600000, 200000),
    '/N_negative_startup_protection/N19_NOT_PERMIT': ('permit', (pcb.In2_Cu, pcb.In3_Cu), 600000, 200000),
    '/M_rail_monitor/V5_REG_WINDOW_OK': ('window', (pcb.F_Cu, pcb.In5_Cu), 600000, 200000),
    '/E_rail_disconnect/DIG_OUTPUT_OK': ('dig-output-ok', (pcb.F_Cu, pcb.In5_Cu), 600000, 200000),
    '/N_negative_startup_protection/N12_READY': ('n12-ready', (pcb.F_Cu, pcb.In4_Cu), 600000, 200000),
    '/N_negative_startup_protection/N19_PCLR0': ('n19-pclr0', (pcb.F_Cu, pcb.In3_Cu), 600000, 200000),
    '/N_negative_startup_protection/N19_PCLR1': ('n19-pclr1', (pcb.F_Cu, pcb.B_Cu), 600000, 200000),
    '/F_fan_health_protection/TEMP_L_ADC': ('temp-l-adc', (pcb.F_Cu, pcb.In2_Cu), 600000, 300000),
    '/M_rail_monitor/N12_OV_SENSE': ('n12-ov-sense', (pcb.F_Cu, pcb.In5_Cu), 600000, 200000),
    '/M_rail_monitor/P12_UV_SENSE': ('p12-uv-sense', (pcb.F_Cu, pcb.B_Cu), 650000, 210000),
    '/M_rail_monitor/P12_OV_OK': ('p12-ov-ok', (pcb.F_Cu, pcb.B_Cu, pcb.B_Cu), 600000,
                                 (210000, 210000, 200000)),
    '/M_rail_monitor/NBIAS_R_UV_OK': ('nbias-r-uv-ok', (pcb.F_Cu, pcb.In5_Cu), 600000, 210000),
    '/P_power_supply/P03_A_ENABLE': ('p03-a-enable', (pcb.F_Cu, pcb.B_Cu), 600000, 200000),
    '/P_power_supply/P03_D_MODE': ('p03-d-mode', (pcb.F_Cu, pcb.B_Cu), 600000, 200000),
    '/E_rail_disconnect/E28_TIMEOUT_RAW': ('e28-timeout-raw', (pcb.In2_Cu, pcb.B_Cu), 600000, 200000),
    '/E_rail_disconnect/POS_OUTPUT_READY': ('pos-output-ready', (pcb.In2_Cu, pcb.B_Cu), 600000, 200000),
    '/P_power_supply/P03_MON_REF': ('p03-mon-ref', (pcb.F_Cu, pcb.B_Cu), 600000, 200000),
    '/N_negative_startup_protection/N12_CLAMPS_RELEASE_BUFFER_MID': (
        'n12-clamps-release-buffer-mid', (pcb.F_Cu, pcb.In2_Cu), 650000, 200000),
    'PWR_PROTECT_REF': ('pwr-protect-ref', (pcb.In5_Cu, pcb.B_Cu), 650000, 320000),
    'PWR_E28_NOT_FAULT': ('pwr-e28-not-fault', (pcb.F_Cu, pcb.In3_Cu, pcb.B_Cu),
                          600000, (200000, 240000, 200000)),
    '/N_negative_startup_protection/GLOBAL_VALID': ('global-valid', (pcb.F_Cu, pcb.B_Cu), 600000, 200000),
    '/N_negative_startup_protection/N12_NOT_SAFE': ('n12-not-safe', (pcb.F_Cu, pcb.In3_Cu), 650000, 210000),
    '/N_negative_startup_protection/N12_WDO': ('n12-wdo', (pcb.F_Cu, pcb.B_Cu), 600000, 200000),
    '/N_negative_startup_protection/N19_BIAS_VALID': ('n19-bias-valid', (pcb.F_Cu, pcb.In3_Cu), 600000, 200000),
}


BIAS_VALID = '/N_negative_startup_protection/N19_BIAS_VALID'


def control_terminals(net):
    """Return the expected layer and width of every branch at a moved via."""
    _, layers, _, widths = CONTROL_VIAS[net]
    if isinstance(widths, int):
        widths = (widths,) * len(layers)
    return zip(layers, widths, strict=True)


def bias_pad(board):
    pad = board.FindFootprintByReference('N_U27').FindPadByNumber('7')
    if (pad.GetNetname() != BIAS_VALID or not pad.IsOnLayer(pcb.F_Cu)
            or tuple(pad.GetPosition()) != (182250000, 177450000)):
        raise ValueError('N_U27.7 must remain on its original bias signal and land')
    return tuple(pad.GetPosition())


def control_move(boards, candidate, original, updated, net):
    """Check terminations and drill geometry of a recorded control via."""
    stem, _, diameter, width = CONTROL_VIAS[net]
    record = candidate / (stem + '-via.json')
    if not record.exists():
        return {}
    move = json.loads(record.read_text())
    via = move['via']
    for board, table, key in zip(boards, [original, updated], ['before_mm', 'after_mm']):
        p = tuple(round(x * 1e6) for x in move[key])
        item = next(t for t in board.GetTracks() if uid(t) == via)
        if (not isinstance(item, pcb.PCB_VIA) or item.GetViaType() != pcb.VIATYPE_THROUGH
                or item.TopLayer() != pcb.F_Cu or item.BottomLayer() != pcb.B_Cu
                or table[via] != (net, p, p, pcb.F_Cu, diameter, 300000)):
            raise ValueError(f'Wrong {net} via geometry or position')
        branches = [t[3:] for t in table.values() if t[0] == net and p in t[1:3] and t[-1] is None]
        expected = [(layer, w, None) for layer, w in control_terminals(net)]
        if net == BIAS_VALID:
            bias_pad(board)
            if key == 'after_mm':
                # The via now taps the front trace leading to N_U27.7.
                expected.append((pcb.F_Cu, width, None))
        if sorted(branches) != sorted(expected):
            raise ValueError(f'Wrong {net} branches')
    return {via: move}


def mcap_changes(original, updated, candidate):
    """Account for the two obsolete leads and all replacement copper at E_U4."""
    path = candidate / 'mcap.json'
    if not path.is_file():
        return {}
    row = json.loads(path.read_text())
    removed, added = row['removed'], row['added']
    if (len(set(removed)) != len(removed) or len(set(added)) != len(added)
            or not set(removed) <= original.keys() - updated.keys()
            or not set(added) <= updated.keys() - original.keys()):
        raise ValueError('Unexpected MCAP track identities')
    cap = '/E_rail_disconnect/N12_MCAP2'
    rail = 'PWR_N12'
    old_cap = {k for k, t in original.items() if t[0] == cap}
    old_resistor = (rail, (65371000, 145421349), (66209000, 145421348), pcb.B_Cu, 260000, None)
    if (len(removed) != 5 or set(removed[:4]) != old_cap
            or original[removed[4]] != old_resistor):
        raise ValueError('Unexpected original MCAP routing')

    def segment(net, a, b, layer):
        return net, a, b, layer, 200000, None

    def via(net, p):
        return net, p, p, pcb.F_Cu, 600000, 300000

    cv, rv, fv = (117550000, 130720000), (117560000, 128260000), (113450000, 127300000)
    bend = (114290000, 128005000)
    expected = [
        segment(cap + '_LIMIT', (116020000, 130050000), (118910000, 129912500), pcb.B_Cu),
        segment(cap, (116500000, 131635000), cv, pcb.F_Cu),
        via(cap, cv),
        segment(cap, cv, (116020000, 131950000), pcb.B_Cu),
        segment(rail, (118910000, 128087500), rv, pcb.B_Cu),
        via(rail, rv),
        segment(rail, rv, bend, pcb.In2_Cu),
        segment(rail, bend, fv, pcb.In2_Cu),
        via(rail, fv),
        segment(rail, fv, (113800000, 126000000), pcb.F_Cu),
    ]
    if [updated[k] for k in added] != expected:
        raise ValueError('Unexpected MCAP connection, layer, width or drill')
    return row


def divider_changes(original, updated, candidate):
    """Check both leads of the 5 V monitor pair, including its ground return."""
    path = candidate / 'divider.json'
    if not path.is_file():
        return {}
    row = json.loads(path.read_text())
    removed, added = row['removed'], row['added']
    sense, ground = '/M_rail_monitor/V5_REG_UV_SENSE', 'PWR_AGND'
    previous = [
        (ground, (127912500, 33500000), (128975000, 33059900), pcb.F_Cu, 300000, None),
        (ground, (123445720, 34339721), (123100000, 35000000), pcb.F_Cu, 250000, None),
        (sense, (124614721, 32379280), (125672181, 32963287), pcb.F_Cu, 250000, None),
    ]
    if (not set(removed) <= original.keys() - updated.keys()
            or [original[k] for k in removed] != previous):
        raise ValueError('Unexpected original monitor divider leads')

    def run(net, layer, width, points):
        return [(net, a, b, layer, width, None) for a, b in zip(points, points[1:])]

    via = (112360000, 131000000)
    expected = run(sense, pcb.In4_Cu, 210000, [
        (123188374, 123861016), (117935000, 128896016), (115235000, 128716016),
        (114965000, 128446016), (112850000, 128446016), (112400000, 128986016), via,
    ])
    expected.append((sense, via, via, pcb.F_Cu, 600000, 300000))
    expected.extend(run(sense, pcb.B_Cu, 210000, [
        via, (111120000, 130050000), (108075000, 131197500),
    ]))
    expected.extend(run(ground, pcb.B_Cu, 200000, [
        (108075000, 133022500), (109380000, 131570000), (109920000, 131570000),
        (111120000, 131950000), (110853000, 133743000),
    ]))
    if (not set(added) <= updated.keys() - original.keys()
            or [updated[k] for k in added] != expected):
        raise ValueError('Unexpected monitor divider net, geometry, width or drill')
    return row


def divider_placement(old, new):
    positions = {
        'M_C25': [((124000000, 33000000), -90, pcb.F_Cu),
                  ((111120000, 131000000), -90, pcb.B_Cu)],
        'M_R75': [((127000000, 33500000), 0, pcb.F_Cu),
                  ((108075000, 132110000), -90, pcb.B_Cu)],
    }
    return check_back_placements(old, new, positions)


def n12_divider_changes(original, updated, candidate):
    """Verify the complete reference chain from REF_2V5 to the comparator tap."""
    path = candidate / 'n12-divider.json'
    if not path.is_file():
        return {}
    row = json.loads(path.read_text())
    removed, added = row['removed'], row['added']
    ground = 'PWR_AGND'
    ref = '/M_rail_monitor/REF_2V5'
    sense = '/M_rail_monitor/N12_OV_REF'
    base, mid = sense + '_BASE', sense + '_MID'
    previous = [
        (ground, (44662500, 37250000), (45495400, 37045400), pcb.F_Cu, 260000, None),
        (ground, (43000000, 33050001), (41475000, 32940100), pcb.F_Cu, 260000, None),
        (ref, (35095000, 37183710), (35824048, 37212351), pcb.F_Cu, 260000, None),
        (sense, (40500000, 35087500), (43000000, 34949999), pcb.F_Cu, 220000, None),
        (mid, (35105000, 35359103), (37540001, 35359099), pcb.F_Cu, 220000, None),
        (base, (40500000, 36912500), (42837500, 37250000), pcb.F_Cu, 220000, None),
        (base, (38100000, 36962500), (40500000, 36912500), pcb.F_Cu, 220000, None),
        (ref, (35824048, 37212351), (35824048, 37212351), pcb.F_Cu, 650000, 300000),
    ]
    if (not set(removed) <= original.keys() - updated.keys()
            or [original[k] for k in removed] != previous):
        raise ValueError('Unexpected original negative rail divider leads')
    if len(set(added)) != len(added) or not set(added) <= updated.keys() - original.keys():
        raise ValueError('Unexpected new negative rail divider copper')
    expected = []

    def trace(net, layer, width, *points):
        expected.extend((net, a, b, layer, width, None) for a, b in zip(points, points[1:]))

    def via(net, point):
        expected.append((net, point, point, pcb.F_Cu, 600000, 300000))

    a, b, c = (112600000, 140250000), (119450000, 133450000), (118950000, 137250000)
    tap = (109450000, 138242500)
    trace(sense, pcb.B_Cu, 200000, tap, (111250000, 140050000), (112400000, 140050000), a)
    via(sense, a)
    trace(sense, pcb.In5_Cu, 200000, a, (112600000, 140000000),
          (116900000, 135700000), (117200000, 135700000), b)
    via(sense, b)
    trace(sense, pcb.In4_Cu, 200000, b, (119450000, 132450000), (119650000, 132250000),
          (119650000, 131850000), (119800000, 131700000), (122150000, 131700000),
          (122850000, 131000000))
    trace(base, pcb.B_Cu, 220000, (115210000, 137317500), (112750000, 137387500),
          (111390000, 136357500), (109450000, 136417500))
    trace(mid, pcb.B_Cu, 200000, (118130000, 140112500), (116535000, 139167500),
          (115210000, 139142500))
    trace(ref, pcb.In3_Cu, 200000, (120789427, 137220894), (120175000, 136445894),
          (119925000, 136270894), (119475000, 136270894), (119000000, 136770894), c)
    via(ref, c)
    trace(ref, pcb.B_Cu, 200000, c, (118130000, 138287500))
    trace(sense, pcb.B_Cu, 220000, tap, (107290000, 137600001))
    trace(ground, pcb.B_Cu, 220000, (112750000, 139212500), (114000000, 140537500))
    trace(ground, pcb.B_Cu, 220000, (107290000, 139499999), (108510000, 139080000),
          (108990000, 139120000), (109500000, 139537500))
    if [updated[k] for k in added] != expected:
        raise ValueError('Unexpected negative rail divider net, geometry, width or drill')
    return row


def n12_divider_placement(old, new):
    positions = {
        'M_C16': [((43000000, 34000000), 90, pcb.F_Cu),
                  ((107290000, 138550000), -90, pcb.B_Cu)],
        'M_R45': [((34500000, 36000000), 90, pcb.F_Cu),
                  ((118130000, 139200000), -90, pcb.B_Cu)],
        'M_R46': [((38100000, 36050000), -90, pcb.F_Cu),
                  ((115210000, 138230000), 90, pcb.B_Cu)],
        'M_R47': [((43750000, 37250000), 0, pcb.F_Cu),
                  ((112750000, 138300000), -90, pcb.B_Cu)],
        'M_R48': [((40500000, 36000000), 90, pcb.F_Cu),
                  ((109450000, 137330000), -90, pcb.B_Cu)],
    }
    return check_back_placements(old, new, positions)


def zone_changes(old, new):
    """Compare every zone outline, including the controller's routing keepout."""
    def zones(board):
        result = {}
        for z in board.Zones():
            poly = z.Outline()
            outlines = tuple(
                tuple((p.x, p.y) for p in poly.COutline(i).CPoints())
                for i in range(poly.OutlineCount())
            )
            result[uid(z)] = (z.GetNetname(), z.GetLayerSet().FmtHex(), outlines)
        return result

    prior, current = zones(old), zones(new)
    if prior.keys() != current.keys():
        raise ValueError('Zone identities changed')
    changed = {k for k in prior if prior[k] != current[k]}
    report = {}
    for k in sorted(changed):
        net, layers, rings = prior[k]
        if (current[k][:2] != (net, layers) or len(rings) != 1 or len(current[k][2]) != 1):
            raise ValueError(f'Unexpected zone change at {k}')
        before, after = Polygon(rings[0]), Polygon(current[k][2][0])
        report[k] = dict(net=net, before_mm2=round(before.area / 1e12, 6),
                         after_mm2=round(after.area / 1e12, 6))
    return report


def mcap_placement(old, new):
    """Validate E_C15 and E_R31 against the original 0805 packages."""
    positions = {
        'E_C15': [((120000000, 125000000), 180, pcb.F_Cu),
                  ((116020000, 131000000), -90, pcb.B_Cu)],
        'E_R31': [((67500000, 145500000), 0, pcb.B_Cu),
                  ((118910000, 129000000), -90, pcb.B_Cu)],
    }
    return check_back_placements(old, new, positions)


def check_back_placements(old, new, positions):
    for ref, expected in positions.items():
        a, b = [board.FindFootprintByReference(ref) for board in (old, new)]
        if (uid(a) != uid(b) or a.GetValue() != b.GetValue()
                or a.GetFPIDAsString() != b.GetFPIDAsString()
                or [placements(board)[uid(a)][1:] for board in (old, new)] != expected):
            raise ValueError(f'Unexpected {ref} footprint or placement')
        for pad in a.Pads():
            other = b.FindPadByNumber(pad.GetNumber())
            if (uid(pad) != uid(other) or pad.GetNetname() != other.GetNetname()
                    or pad.GetShape() != other.GetShape() or pad.GetSize() != other.GetSize()
                    or not other.IsOnLayer(pcb.B_Cu)):
                raise ValueError(f'Unexpected pad change at {ref}')
    return positions


def check_detours(original, updated, candidate, moved=frozenset()):
    """Verify ordered, same-width and same-layer replacements of complete paths."""
    ledger = candidate / 'detours.json'
    changes = json.loads(ledger.read_text()) if ledger.is_file() else []
    removed = original.keys() - updated.keys()
    added = updated.keys() - original.keys()
    for record in (mcap_changes, divider_changes, n12_divider_changes):
        pair = record(original, updated, candidate)
        removed.difference_update(pair.get('removed', []))
        added.difference_update(pair.get('added', []))
    for key in original.keys() & updated.keys():
        if original[key] != updated[key] and key not in moved:
            raise ValueError(f'Existing track or via modified in place: {key}')

    # For a logged via relocation every trace end must follow the same via.
    via_ends = {}
    for via in moved:
        net, pos, _, _, _, drill = original[via]
        if drill and net in CONTROL_VIAS:
            for layer, width in control_terminals(net):
                via_ends[((net, layer, width), pos)] = updated[via][1]

    def follow(chain, table, allowed, used):
        if not chain:
            raise ValueError('Empty detour')
        length = 0
        for i, part in enumerate(chain):
            if part not in allowed or part in used:
                raise ValueError(f'Invalid detour segment: {part}')
            used.add(part)
            n, a, b, layer, width, drill = table[part]
            if i == 0:
                spec, start, current = (n, layer, width), a, a
            if (n, layer, width) != spec or a != current or a == b or drill is not None:
                raise ValueError(f'Broken detour or changed trace properties: {part}')
            length += dist(a, b)
            current = b
        return (spec, start, current), length

    seen, used = set(), set()
    details = {}
    for row in changes:
        before, after = row['before'], row['after']
        old, length = follow(before, original, removed, seen)
        new, replacement = follow(after, updated, added, used)
        spec, a, b = old
        expected = (spec, via_ends.pop((spec, a), a), via_ends.pop((spec, b), b))
        if spec == (BIAS_VALID, pcb.F_Cu, 200000) and b != expected[2]:
            # Validate the changed order of the junctions explicitly. The original
            # path passed through pin 7 before reaching the via. The replacement
            # passes through the via before terminating at that same pad.
            pad = (182250000, 177450000)
            via = expected[2]
            if (len(before) != 3 or len(after) != 3 or original[before[-1]][1] != pad
                    or updated[after[0]][2] != via
                    or original[before[0]][2] != updated[after[1]][2]):
                raise ValueError('Broken N19_BIAS_VALID tap at N_U27.7')
            expected = (spec, a, pad)
        if expected != new:
            raise ValueError(f'Detour changed its net, layer, width or endpoints: {before[0]}')
        (net, layer, width), start, end = old
        details[before[0]] = {
            'net': net, 'width_mm': width / 1e6, 'old_segments': len(before),
            'segments': len(after), 'extra_length_mm': round((replacement - length) / 1e6, 6),
        }
    if via_ends:
        raise ValueError('Missing replacement at moved control via')
    if seen != removed:
        raise ValueError('Removed tracks differ from the detour record')
    return details, used


def compare(parent, candidate):
    before, after = [folder / 'power_protection.kicad_pcb' for folder in (parent, candidate)]
    old, new = [pcb.LoadBoard(str(path.resolve())) for path in (before, after)]
    original, updated = tracks(old), tracks(new)
    moves = ground_moves(old, new, candidate)
    fan = fan_return((old, new), candidate, original, updated)
    timing = timing_moves(old, new, candidate)
    vin = floating_timing(old, new, candidate, original, updated)
    bias = floating_timing(old, new, candidate, original, updated, bias=True)
    reset = reset_move(old, new, candidate, original, updated)
    refs = {r['ref'] for r in timing.values()}
    if vin:
        refs.add('N_C8')
    controls = {}
    for net, (stem, *_) in CONTROL_VIAS.items():
        record = control_move((old, new), candidate, original, updated, net)
        if record:
            controls[stem.replace('-', '_') + '_via_moves'] = record
    control_ids = {key for record in controls.values() for key in record}
    if bias:
        refs.add('N_C10')
    moved = (reset | control_ids | moved_ids(moves) | set(fan)
             | moved_ids(timing))
    details, detours = check_detours(original, updated, candidate, moved)
    added = updated.keys() - original.keys()

    mcap = mcap_placement(old, new) if (candidate / 'mcap.json').is_file() else {}
    refs.update(mcap)
    divider = divider_placement(old, new) if (candidate / 'divider.json').is_file() else {}
    refs.update(divider)
    n12 = n12_divider_placement(old, new) if (candidate / 'n12-divider.json').is_file() else {}
    refs.update(n12)

    def stationary(board):
        return {k: v for k, v in placements(board).items() if v[0] not in refs}

    if stationary(old) != stationary(new):
        raise ValueError('A footprint changed position or orientation')
    pins, a = pad_groups(old)
    new_pins, b = pad_groups(new)
    if pins.keys() != new_pins.keys() or any(
            value[:3] != new_pins[key][:3] or value[0] not in refs and value != new_pins[key]
            for key, value in pins.items()):
        raise ValueError('Pad identities, nets, layers or locations changed')
    split = {pins[u][:3] for u, anchor in a.items() if b[u] != b[anchor]}

    def counts(groups):
        return Counter(pins[u][2] for u in set(groups.values()))

    joins = counts(a) - counts(b)
    gaps = land_clearance(new, added | reset | control_ids
                          | set(moves) | set(fan) | set(timing))
    opens = open_pairs(new, b, candidate / 'drc.json')
    if opens != open_pairs(new, b, candidate / 'reload.json'):
        raise ValueError("Open pad groups differ after reload")
    remaining = Counter()
    for ((net, _), _), count in opens.items():
        remaining[net] += count
    if remaining != Counter({net: n - 1 for net, n in counts(b).items() if n > 1}):
        raise ValueError("DRC opens disagree with the physical pad groups")
    results = {
        'parent_sha256': hashlib.sha256(before.read_bytes()).hexdigest(),
        'board_sha256': hashlib.sha256(after.read_bytes()).hexdigest(),
        'zones': len(new.Zones()),
        'assigned_pads': len(pins),
        'unchanged_placements': len(stationary(new)),
        'original_tracks_and_vias_retained': len((original.keys() & updated.keys()) - moved),
        'new_vias': sum(updated[key][-1] is not None for key in added),
        'new_segments': sum(updated[key][-1] is None for key in added),
        'minimum_clearances': gaps,
        'groups_before': len(set(a.values())),
        'groups_after': len(set(b.values())),
        'split_groups_affected_pads': sorted(split),
        'joins': sum(joins.values()),
        'joins_by_net': dict(sorted(joins.items())),
        'matching_opens_after_reload': sum(remaining.values()),
        'opens_by_net': dict(sorted(remaining.items())),
        'open_pad_groups': open_pad_groups(pins, b, remaining),
        'added_copper_by_net': route_summary(new, updated, added - detours),
    }
    if divider:
        results['divider_placements'] = divider
    if n12:
        results['n12_divider_placements'] = n12
    if (n12 or divider) and zone_changes(old, new):
        raise ValueError('Zone changes during monitor divider relocation')
    if mcap:
        results['mcap_placements'] = mcap
        results['zone_edits'] = zone_changes(old, new)
    if moves:
        results['ground_via_moves'] = moves
    if bias:
        results['bias_timing'] = bias
    if vin:
        results['vin_timing'] = vin
    results.update(controls)
    if timing:
        results['timing_moves'] = timing
    if fan:
        results['fan_supply_via_moves'] = fan
    if details:
        results['detours'] = details
        results['detour_segments'] = len(detours)
    print(json.dumps(results, indent=2))
    if split or min(gaps.values(), default=1) <= 0:
        raise SystemExit(1)


if __name__ == '__main__':
    compare(*(Path(arg) for arg in sys.argv[1:]))
