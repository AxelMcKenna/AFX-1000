"""Verify LT3090 DD pads and measure installed-link stud centers on a KiCad project.

Run with the KiCad 10 Python bindings. Straight-line separation is a lower bound
on the center-to-center route. It gives no clearance or resistance guarantee.
"""
import hashlib
import json
from math import dist
from pathlib import Path
import sys

import pcbnew as pcb


def measure(directory):
    path = directory / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path.resolve()))
    parts = {f.GetReference(): f for f in board.GetFootprints()}

    def pins(ref):
        names = {}
        for pad in parts[ref].Pads():
            pin, net = pad.GetNumber(), pad.GetNetname()
            if pin and names.setdefault(pin, net) != net:
                raise ValueError(f'Conflicting net for {ref}.{pin}')
        return names

    regulators = {}
    for ref, rail, raw in [('P_U10', '19', '22'), ('P_U11', '12', '17')]:
        source = '/P_power_supply/RAW_N' + raw
        output = 'PWR_N' + rail + '_SOURCE'
        expected = {str(i): source for i in [1, 2, 3, 4, 11]}
        expected.update({'5': 'PWR_AGND', '6': 'PWR_5V_DIG_SRC',
                         '7': '/P_power_supply/N' + rail + '_SET', '8': 'PWR_AGND',
                         '9': output, '10': output})
        if pins(ref) != expected:
            raise ValueError(f'{ref} LT3090 DD pin mismatch: {pins(ref)}')
        regulators[ref] = pins(ref)

    links = {}
    for net, a, b, limit in [('PWR_5V_DIG_SRC', 'P_J23', 'E_J11', 110),
                             ('PWR_V5_REG_SRC', 'P_J24', 'E_J10', 190)]:
        if any(pins(r) != {'1': net} for r in (a, b)):
            raise ValueError(f'Unexpected stud nets on {a} or {b}')
        centers = {r: [v / 1e6 for v in parts[r].GetPosition()] for r in (a, b)}
        distance = dist(centers[a], centers[b])
        links[net] = {'centers_mm': centers, 'separation_mm': round(distance, 4),
                      'max_conductor_length_mm': limit,
                      'limit_minus_separation_mm': round(limit - distance, 4)}
    return {'board_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'LT3090_DD_pads': regulators, 'studs': links,
            'installed_link_verified': False}


if __name__ == '__main__':
    print(json.dumps(measure(Path(sys.argv[1])), indent=2))
