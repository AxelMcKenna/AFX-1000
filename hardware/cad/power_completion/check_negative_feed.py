"""Screen new negative 12 V branches, using only their straight trace resistance.

Usage: python check_negative_feed.py PARENT_DIRECTORY CANDIDATE_DIRECTORY
Covers the added traces between the switch pad, header and capacitor only.
Excludes via barrels, lands, existing copper, loads and their return network.
"""
from collections import defaultdict
import hashlib
import json
from math import dist
from pathlib import Path
import sys

import pcbnew as pcb

from verify_routing import tracks

NET = 'PWR_N12_POST_NF'
TERMINALS = {'E_Q7.3', 'E_J1.5', 'N_C41.2'}
RHO20 = 1.724e-8
ALPHA = 0.00393
LOAD_A = 0.151


def measure(parent, candidate):
    paths = [d / 'power_protection.kicad_pcb' for d in (parent, candidate)]
    old = tracks(pcb.LoadBoard(str(paths[0].resolve())))
    board = pcb.LoadBoard(str(paths[1].resolve()))
    new = tracks(board)
    segments, vias = [], set()
    for uid in sorted(new.keys() - old.keys()):
        net, start, end, layer, width, drill = new[uid]
        if net != NET:
            continue
        if drill is None:
            segments.append((start, end, layer, width))
        else:
            vias.add(start)

    def node(xy, layer):
        return (xy, None if xy in vias else layer)

    edges = defaultdict(list)
    for a, b, layer, width in segments:
        for u, v in [(a, b), (b, a)]:
            edges[node(u, layer)].append((node(v, layer), dist(u, v) / width, dist(u, v) / 1e6))
    pads = defaultdict(list)
    for pad in board.GetPads():
        if pad.GetNetname() == NET:
            pads[f'{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}'].append(pad)
    ends = {}
    for (xy, layer), neighbors in edges.items():
        if len(neighbors) != 1:
            continue
        matches = [label for label in TERMINALS if any(
            (layer is None or pad.IsOnLayer(layer)) and pad.HitTest(pcb.VECTOR2I(*xy))
            for pad in pads[label])]
        if len(matches) != 1 or matches[0] in ends:
            raise ValueError(f'Unexpected branch endpoint at {xy}')
        ends[matches[0]] = (xy, layer)
    if set(ends) != TERMINALS or len(edges) != len(segments) + 1:
        raise ValueError('Expected a three-terminal tree on the new negative feed')
    seen = {}
    pending = [(ends['E_Q7.3'], 0., 0., 0)]
    while pending:
        key, squares, length, count = pending.pop()
        if key in seen:
            continue
        count += int(key[0] in vias)
        seen[key] = (squares, length, count)
        for other, s, mm in edges[key]:
            pending.append((other, squares + s, length + mm, count))
    if len(seen) != len(edges):
        raise ValueError('Disconnected trace ends in feed')
    branches = {}
    for terminal in sorted(TERMINALS - {'E_Q7.3'}):
        squares, length, count = seen[ends[terminal]]
        estimates = []
        for thickness in (35, 70):
            for temp in (20, 100):
                resistance = RHO20 * (1 + ALPHA * (temp - 20)) * squares / (thickness * 1e-6)
                estimates.append(dict(copper_um=thickness, conductor_c=temp,
                                      trace_mohm=round(resistance * 1000, 4),
                                      drop_mv=round(resistance * LOAD_A * 1000, 4)))
        branches[terminal] = dict(length_mm=round(length, 4), vias_encountered=count,
                                  squares=round(squares, 4), scenarios=estimates)
    return dict(parent_sha256=hashlib.sha256(paths[0].read_bytes()).hexdigest(),
                board_sha256=hashlib.sha256(paths[1].read_bytes()).hexdigest(), net=NET,
                from_pad='E_Q7.3', load_a_one_branch_at_a_time=LOAD_A,
                rho_20_ohm_m=RHO20, alpha_per_c=ALPHA, branches=branches,
                scope='Added trace centerlines only. Assumed uniform copper and temperature. '
                      'No barrel, pad, existing copper or return resistance included.',
                load_qualified=False)


if __name__ == '__main__':
    print(json.dumps(measure(*(Path(d) for d in sys.argv[1:])), indent=2))
