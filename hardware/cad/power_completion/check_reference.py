"""Screen added and retained power-board tracks against saved PWR_AGND fills.

Usage: python check_reference.py PARENT_DIRECTORY CANDIDATE_DIRECTORY
Requires KiCad 10 pcbnew, Shapely 2 and NumPy. This geometric screen makes
no assumptions about the electrical return path or the unreferenced layers.
"""

import hashlib
import json
import sys
from collections import defaultdict
from math import ceil, dist
from pathlib import Path

import numpy as np
import pcbnew as pcb
from shapely import Polygon, contains_xy, prepare, union_all

from verify_routing import (CONTROL_VIAS, check_detours, control_move, fan_return,
                            ground_moves, moved_ids, reset_move, timing_moves, tracks)

STEP_MM = 0.1
REFERENCE = {
    pcb.F_Cu: pcb.In1_Cu, pcb.In2_Cu: pcb.In1_Cu,
    pcb.In5_Cu: pcb.In6_Cu, pcb.B_Cu: pcb.In6_Cu,
}


def plane(board, layer):
    def points(line):
        return [(p.x, p.y) for p in line.CPoints()]

    shapes = []
    for zone in board.Zones():
        if zone.GetNetname() != 'PWR_AGND' or zone.GetIsRuleArea() or not zone.IsOnLayer(layer):
            continue
        fill = zone.GetFilledPolysList(layer)
        for i in range(fill.OutlineCount()):
            holes = [points(fill.CHole(i, j)) for j in range(fill.HoleCount(i))]
            shapes.append(Polygon(points(fill.COutline(i)), holes).buffer(0))
    if not shapes:
        raise ValueError(f'Missing ground fills on {board.GetLayerName(layer)}')
    copper = union_all(shapes)
    prepare(copper)
    return copper


def measure(parent, candidate):
    paths = [folder / 'power_protection.kicad_pcb' for folder in (parent, candidate)]
    old, new = [pcb.LoadBoard(str(p.resolve())) for p in paths]
    prior, current = tracks(old), tracks(new)
    moved = moved_ids(ground_moves(old, new, candidate))
    moved.update(moved_ids(timing_moves(old, new, candidate)))
    moved.update(reset_move(old, new, candidate, prior, current))
    for net in CONTROL_VIAS:
        moved.update(control_move((old, new), candidate, prior, current, net))
    moved.update(fan_return((old, new), candidate, prior, current))
    _, detours = check_detours(prior, current, candidate, moved)
    rows = defaultdict(lambda: defaultdict(float))
    losses = []
    for ref in sorted(set(REFERENCE.values())):
        before, after = plane(old, ref), plane(new, ref)
        for key, (net, start, end, layer, _, drill) in sorted(current.items()):
            if drill is not None or net == 'PWR_AGND':
                continue
            length = dist(start, end) / 1e6
            category = 'detour' if key in detours or key in moved else 'added'
            if layer not in REFERENCE:
                if (key not in prior or key in moved) and ref == pcb.In1_Cu:
                    rows[net][category + '_other_layers_mm'] += length
                continue
            if REFERENCE[layer] != ref:
                continue
            count = max(1, ceil(length / STEP_MM))
            t = (np.arange(count) + 0.5) / count
            x, y = (a + t * (b - a) for a, b in zip(start, end))
            backed = contains_xy(after, x, y)
            if key not in prior or key in moved:
                rows[net][category + '_screened_mm'] += length
                rows[net][category + '_over_void_mm'] += length * np.mean(~backed)
            else:
                lost = contains_xy(before, x, y) & ~backed
                if lost.any():
                    rows[net]['retained_lost_coverage_mm'] += length * np.mean(lost)
                    indices = np.flatnonzero(lost)
                    for run in np.split(indices, np.where(np.diff(indices) > 1)[0] + 1):
                        midpoint = run[len(run) // 2]
                        losses.append({
                            'net': net, 'track_uuid': key, 'layer': new.GetLayerName(layer),
                            'sample_mm': [round(float(axis[midpoint]) / 1e6, 5) for axis in (x, y)],
                            'length_mm': round(length * len(run) / count, 4),
                        })
    totals = defaultdict(float)
    for row in rows.values():
        for key, value in row.items():
            totals[key] += value

    def rounded(row):
        return {k: round(float(v), 4) for k, v in sorted(row.items())}

    return {
        'parent_sha256': hashlib.sha256(paths[0].read_bytes()).hexdigest(),
        'board_sha256': hashlib.sha256(paths[1].read_bytes()).hexdigest(),
        'maximum_sample_step_mm': STEP_MM,
        'reference_layers': {new.GetLayerName(k): new.GetLayerName(v) for k, v in REFERENCE.items()},
        'totals': rounded(totals),
        'retained_losses': sorted(losses, key=lambda row: -row['length_mm']),
        'by_net': {net: rounded(row) for net, row in sorted(rows.items())},
    }


if __name__ == '__main__':
    print(json.dumps(measure(*(Path(p) for p in sys.argv[1:])), indent=2))
