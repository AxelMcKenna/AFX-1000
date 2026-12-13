"""Verify the remaining RAW5 ports and common ground after TBP18.

Run with KiCad 10 pcbnew on a filled power project. Pad connectivity is a
necessary condition only. This does not model the installed harness,
ground offsets or return currents.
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
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    retired = ['P_J20', 'P_J21', 'P_J106']
    if any(ref in footprints for ref in retired):
        raise ValueError('Recheck the TBP18 terminal retirement and return design')

    def pad(label):
        ref, number = label.split('.')
        item = footprints[ref].FindPadByNumber(number)
        if not item:
            raise ValueError(f'Missing pad {label}')
        return item

    def same_group(labels, net):
        first = pad(labels[0])
        connected = {p.m_Uuid.AsString() for p in board.GetConnectivity().GetConnectedItems(first)}
        connected.add(first.m_Uuid.AsString())
        for label in labels:
            terminal = pad(label)
            if terminal.GetNetname() != net or terminal.m_Uuid.AsString() not in connected:
                raise ValueError(f'{label} must share {net} with {labels[0]}')

    ground = ['F_J201.2', 'P_C206.2', 'P_C254.2', 'E_J7.1', 'E_J8.1']
    inputs = ['F_J201.1', 'F_U201.1', 'F_U301.1', 'F_U401.1']
    same_group(ground, 'PWR_AGND')
    same_group(inputs, 'PWR_5V_DIG_SRC')
    if pad('P_J23.1').GetNetname() != 'PWR_5V_DIG_SRC':
        raise ValueError('Digital source terminal assignment changed')
    stud = [v / 1e6 for v in footprints['P_J23'].GetPosition()]
    positive = [v / 1e6 for v in pad('F_J201.1').GetPosition()]
    schematic = directory / 'F_fan_power_health.kicad_sch'
    return {
        'board_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'fan_sheet_sha256': hashlib.sha256(schematic.read_bytes()).hexdigest(),
        'retired_ports_absent': retired,
        'fan_sheet_references_retired_return': 'P03J23/J21' in schematic.read_text(),
        'connected_ground_pads': ground,
        'connected_raw5_inputs': inputs,
        'P_J23_center_to_F_J201_pin1_XY_mm': round(dist(stud, positive), 4),
        'return_resistance_verified': False,
        'harness_verified': False,
    }


if __name__ == '__main__':
    print(json.dumps(measure(Path(sys.argv[1])), indent=2))
