"""Verify the provisional codec placement and the routed audio clock links.

Run with KiCad 10 and Shapely 2, passing the new signal project directory.
Distances use the nominal body only. Copper lengths omit vertical barrels.
"""
import json
import math
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Point, LineString, union_all

BASE = Path(__file__).resolve().parent
OLD = BASE / 'native-routes-137'
sys.path.insert(0, str(OLD))
sys.path.insert(0, str(BASE.parent / 'power_completion'))
import check_ground
from check_supply_planes import fill
from check_feed_corridors import xy
from verify_routing import pad_groups

NAMES = ('LINK_BCLK', 'LINK_WS', 'LINK_ADC_DATA')
SUPPORT = ('A_R214', 'A_R215', 'A_R216', 'A_C202', 'A_C206', 'A_C208', 'A_C209')
GROUND = 'LINK_AGND'


def clock_branch(board):
    """Walk from the source resistor to A_J203, stopping at the header pad."""
    def pin(ref):
        return xy(board.FindFootprintByReference(ref).FindPadByNumber('2').GetPosition())

    start, end = pin('A_R214'), pin('A_J203')
    edges = {}
    for t in board.GetTracks():
        if t.GetNetname() == 'LINK_BCLK' and not isinstance(t, pcb.PCB_VIA):
            a, b = xy(t.GetStart()), xy(t.GetEnd())
            edges.setdefault(a, []).append(b)
            edges.setdefault(b, []).append(a)
    visited, length = set(), 0.
    while start != end:
        visited.add(start)
        target, = [q for q in edges[start] if q not in visited]
        length += math.dist(start, target)
        start = target
    return length


def measure(folder):
    board = pcb.LoadBoard(str(folder / 'signal_main.kicad_pcb'))
    assert board.GetCopperLayerCount() == 8
    pads, groups = pad_groups(board)
    nets = {key: val[:3] for key, val in pads.items()}
    planes = {l: fill(board, GROUND, l) for l in (pcb.In1_Cu, pcb.In4_Cu, pcb.In6_Cu)}
    ref = {pcb.F_Cu: planes[pcb.In1_Cu], pcb.In2_Cu: planes[pcb.In1_Cu],
           pcb.In3_Cu: planes[pcb.In4_Cu], pcb.In5_Cu: union_all([planes[pcb.In4_Cu], planes[pcb.In6_Cu]]),
           pcb.B_Cu: planes[pcb.In6_Cu]}
    gnd = [xy(t.GetPosition()) for t in board.GetTracks()
           if isinstance(t, pcb.PCB_VIA) and t.GetNetname() == GROUND]
    distances = {}
    for r in SUPPORT:
        fp = board.FindFootprintByReference(r)
        pad = fp.FindPadByNumber('1')
        distances[r] = round(Point(xy(pad.GetPosition())).distance(check_ground.BODY), 5)
    summary = {}
    for n in NAMES:
        length = gap = 0.
        transitions = []
        for t in board.GetTracks():
            if t.GetNetname() != n:
                continue
            if isinstance(t, pcb.PCB_VIA):
                pt = xy(t.GetPosition())
                transitions.append([pt, round(min(math.dist(pt, q) for q in gnd), 5)])
            else:
                line = LineString([xy(t.GetStart()), xy(t.GetEnd())])
                length += line.length
                gap += line.difference(ref[t.GetLayer()]).length
        summary[n] = dict(planar_mm=round(length, 5), outside_adjacent_ground_mm=round(gap, 5),
                          via_to_ground_via_mm=sorted(transitions))
    to_header = clock_branch(board)
    clock = summary['LINK_BCLK']
    clock['to_A_J203_mm'] = round(to_header, 5)
    clock['processor_side_total_mm'] = round(clock['planar_mm'] - to_header, 5)
    return nets, groups, dict(pad1_to_body_mm=distances, links=summary, ground_vias=len(gnd),
                              reference_area_mm2={board.GetLayerName(l): round(g.area, 4)
                                                  for l, g in planes.items()})


def check(folder):
    for ext in ('kicad_sch', 'kicad_dru', 'kicad_pro'):
        for f in OLD.glob('*.' + ext):
            assert f.read_bytes() == (folder / f.name).read_bytes(), f
    check_ground.HERE = folder
    a, poses, _, before = check_ground.inspect(OLD)
    b, now, _, after = check_ground.inspect(folder)
    assert before['pour_prohibited'] == after['pour_prohibited']
    assert not after['body_crossings'] and after['back_covers_body'] and after['centered_body_covered']
    assert after['In1_AGND_mm2'] >= 255.8 and after['body_to_nearest_void_mm'] >= 4.34
    assert set(poses) == set(now) and {r for r in now if poses[r] != now[r]} == set(SUPPORT)
    log = json.loads((folder / 'support.json').read_text())
    kept = set(a) & set(b)
    assert all(a[i] == b[i] for i in kept)
    assert set(b) - kept == set(log['tracks']) | set(log['vias'])
    old_nets, old_groups, before['measurements'] = measure(OLD)
    nets, groups, after['measurements'] = measure(folder)
    assert (nets, groups) == (old_nets, old_groups)
    assert max(after['measurements']['pad1_to_body_mm'].values()) < 6.1
    assert (after['measurements']['links']['LINK_BCLK']['processor_side_total_mm'] <
            before['measurements']['links']['LINK_BCLK']['processor_side_total_mm'])
    for k in set(b) - kept:
        net, coords, layer, width, drill = b[k]
        points = [(x/1e6, y/1e6) for x,y in coords]
        obj = Point(points[0]) if drill else LineString(points)
        assert obj.distance(check_ground.WINDOW) > width/2e6, k
    return dict(parent=before, candidate=after, A_U201=check_ground.check_codec(),
                retained_copper_objects=len(kept), moved=sorted(SUPPORT),
                assigned_pads=len(nets), physical_groups=len(set(groups.values())))


if __name__ == '__main__':
    print(json.dumps(check(Path(sys.argv[1]).resolve()), indent=2))
