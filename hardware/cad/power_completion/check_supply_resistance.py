"""DC screening of the two new center layers, including terminal spreading.

Pass the 8-layer parent and 10-layer candidate directories. Requires SciPy,
NumPy, Shapely 2 and KiCad 10 pcbnew. Uses only the common area on the two
new planes in parallel, with lumped barrels to an assumed common depth.
Both external stud cables and other copper layers are open for this test.
"""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pcbnew as pcb
from shapely import Point, box, LineString, union_all

from check_feed_corridors import pad_shape, xy
from check_local_feed import solve
from check_supply_planes import fill
from check_supply_revision import DIGITAL, ANALOG, require


def measure(parent, candidate):
    path = candidate / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path.resolve()))
    source = list(map(tuple, json.loads((parent/'local23.json').read_text())['sink']))
    added = list(map(tuple, json.loads((candidate/'supply-layout.json').read_text())['vias'].values()))
    added.remove((232.06, 137.99))
    regulator = [(232.06, 137.99), (233.592488, 141.009731)]
    disconnect = [(55.750881, 121.246523), (56.497555, 121.266076),
                  (55.01034, 121.344017), (57.231979, 121.402193)]
    sites = {xy(t.GetPosition()): t.GetNetname() for t in board.GetTracks()
             if isinstance(t, pcb.PCB_VIA) and t.GetDrillValue() == 300000
             and t.GetWidth(pcb.F_Cu) == 600000 and t.GetViaType() == pcb.VIATYPE_THROUGH}

    def run(net, labels, window, bank, steps, load):
        require(all(sites[p] == net for p in bank), 'Check via bank')
        bores = [.3] * len(bank)
        lands = [Point(p).buffer(.30) for p in bank]
        terminals = []
        for label in labels:
            ref, number = label.split('.')
            pad = board.FindFootprintByReference(ref).FindPadByNumber(number)
            require(pad.GetNetname() == net, 'Pad assignment changed')
            outline = pad_shape(pad)
            if ref == 'F_J201':
                pos = xy(pad.GetPosition())
                require(pad.GetDrillSize().x == 1000000 and pos == (19, 161), 'Check fan connector')
                bank.append(pos)
                bores.append(1.)
                lands.append(outline)
                outline = outline.difference(Point(pos).buffer(.57))
            terminals.append(outline)
        common = fill(board, net, pcb.In4_Cu).intersection(fill(board, net, pcb.In5_Cu))
        front = fill(board, net, pcb.F_Cu)
        if 'E_J10.1' in labels:
            # Include existing short front tracks between the E_J10 land and its via bank.
            for t in board.GetTracks():
                if isinstance(t, pcb.PCB_VIA) or t.GetLayer() != pcb.F_Cu or t.GetNetname() != net:
                    continue
                ends = [xy(t.GetStart()), xy(t.GetEnd())]
                if any(v in disconnect for v in ends):
                    front = front.union(LineString(ends).buffer(t.GetWidth()/2e6))
        sheets = [union_all([front, *terminals, *lands]).intersection(window),
                  union_all([common, *lands]).intersection(window)]
        results = []
        cases = [(s, 50, .9, 85, 70) for s in steps]
        cases.extend([(steps[0], 50, 1.6, 85, 70), (steps[0], 25, .9, 35, 35)])
        for step, wall, length, outer, inner in cases:
            row = solve(sheets, terminals, bank, step, wall, length, outer, 2*inner,
                        window=window, bore=np.array(bores))
            row['each_center_layer_um'] = row.pop('inner_um')/2
            row['drop_mV_85C'] = round(load*row['milliohms_85C'], 5)
            results.append(row)
        row = solve(sheets, terminals, bank, steps[-1], 50, .90, 85, 140, window=window,
                    bore=np.array(bores), trace_rho=18., barrel_rho=20., alpha=.0041)
        row['each_center_layer_um'] = row.pop('inner_um')/2
        row.update(material_case='E28 sensitivity', trace_rho_nOhm_m=18.,
                   barrel_rho_nOhm_m=20., alpha_per_C=.0041,
                   drop_mV_85C=round(load*row['milliohms_85C'], 5))
        results.append(row)
        return dict(net=net, pads=labels, example_current_A=load,
                    window_mm=window.bounds, cases=results)

    return dict(board_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                analog_local=run(ANALOG, ['P_U22.10','P_J24.1'], box(187,120,248,162),
                                 regulator+added, [.125,.10,.075], .251),
                analog_distribution=run(ANALOG, ['P_J24.1','E_J10.1'], box(42,120,215,176),
                                        added+disconnect, [.20,.15], .251),
                fan=run(DIGITAL, ['P_J23.1','F_J201.1'], box(14,109,212,163),
                        source, [.175,.125], .433376483))


if __name__ == '__main__':
    print(json.dumps(measure(*(Path(arg) for arg in sys.argv[1:])), indent=2))
