"""Check the new P_L2 switch connection against its saved KiCad parent.

Usage: python check_switch.py PARENT_DIRECTORY CANDIDATE_DIRECTORY
The projected area and clearances are planar, with no electrical model.
"""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import LineString, Point, union_all

from check_reference import plane
from verify_routing import pad_groups, tracks

SW = '/P_power_supply/RAW_N_SW'
FB = ['/P_power_supply/RAW_P_FB', '/P_power_supply/RAW_N_FB']


def measure(parent, candidate):
    paths = [p / 'power_protection.kicad_pcb' for p in (parent, candidate)]
    old, board = [pcb.LoadBoard(str(path.resolve())) for path in paths]
    prior, current = tracks(old), tracks(board)
    added = [current[k] for k in current.keys() - prior.keys() if current[k][0] == SW]
    if not added or any((layer, width, hole) != (pcb.F_Cu, 650000, None)
                        for _, _, _, layer, width, hole in added):
        raise ValueError('Expected 0.65 mm front-layer switch route without vias')
    copper = union_all([LineString([a, b]).buffer(width / 2, quad_segs=64)
                        for _, a, b, _, width, _ in added])
    pins, groups = pad_groups(board)
    switch = {f'{r}.{n}': groups[key] for key, (r, n, net, _, _) in pins.items() if net == SW}
    if set(switch) != {'P_L2.2', 'P_C1.1', 'P_U1.6'} or len(set(switch.values())) != 1:
        raise ValueError('Unexpected switch pad groups')
    distances = {}
    for net in FB:
        candidates = []
        for key, (name, a, b, layer, width, hole) in current.items():
            if name != net or (hole is None and layer != pcb.F_Cu):
                continue
            geom = Point(a) if hole else LineString([a, b])
            candidates.append((copper.distance(geom) - width / 2, key))
        gap, key = min(candidates)
        distances[net] = {'minimum_gap_mm': round(gap / 1e6, 5), 'nearest_uuid': key}
    ground = plane(board, pcb.In1_Cu)
    return {
        'parent_sha256': hashlib.sha256(paths[0].read_bytes()).hexdigest(),
        'board_sha256': hashlib.sha256(paths[1].read_bytes()).hexdigest(),
        'connected_pads': sorted(switch), 'new_front_segments': len(added),
        'added_track_area_mm2': round(copper.area / 1e12, 6),
        'area_outside_In1_ground_fill_mm2': round(copper.difference(ground).area / 1e12, 6),
        'front_feedback_tracks_and_vias': distances,
    }


if __name__ == '__main__':
    print(json.dumps(measure(*(Path(p) for p in sys.argv[1:])), indent=2))
