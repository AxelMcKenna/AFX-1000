"""Compare construction sensitivities for P_U22.10 to P_J24.1.

Use the two actual inner pours at separate depths. Each via ties the sheets
in series along its barrel. Other metal, joints and returns are omitted.
Dimensions in mm except copper and wall thicknesses in micrometres.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'power_completion'))
from check_feed_corridors import pad_shape, xy
from check_local_feed import solve
from check_supply_planes import fill
from check_supply_revision import ANALOG, require


def measure():
    path = HERE / 'power/power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path))
    bank = json.loads((HERE/'power/supply-layout.json').read_text())['vias']
    sites = list(map(tuple, bank.values())) + [(233.592488,141.009731)]
    available = {xy(t.GetPosition()) for t in board.GetTracks()
                 if isinstance(t,pcb.PCB_VIA) and t.GetNetname() == ANALOG
                 and t.GetViaType() == pcb.VIATYPE_THROUGH and t.GetDrillValue() == 300000
                 and all(t.GetWidth(l) == 600000 for l in (pcb.F_Cu,pcb.In4_Cu,pcb.In5_Cu))}
    require(set(sites) <= available and len(set(sites)) == len(sites), 'Transfer vias')
    terminals = []
    for ref, pin in [('P_U22','10'), ('P_J24','1')]:
        pad = board.FindFootprintByReference(ref).FindPadByNumber(pin)
        require(pad.GetNetname() == ANALOG, ref)
        terminals.append(pad_shape(pad))
    window = sh.box(187,120,248,162)
    lands = [sh.Point(p).buffer(.30) for p in sites]
    layers = []
    for layer in [pcb.F_Cu,pcb.In4_Cu,pcb.In5_Cu]:
        copper = fill(board, ANALOG, layer)
        extras = terminals if layer == pcb.F_Cu else []
        layers.append(sh.union_all([copper,*lands,*extras]).intersection(window))
    cases = []
    for outer,inner,wall in [(35,35,25),(70,70,25),(70,70,35),(70,70,50),
                             (85,70,25),(85,70,35),(85,70,50)]:
        for mesh in [.10,.075,.05]:
            row = solve(layers, terminals, sites, mesh, wall, [.70,.90], outer, inner,
                        window=window, trace_rho=18., barrel_rho=20., alpha=.0041)
            row['headroom_milliohms'] = round(1-row['milliohms_85C'],5)
            cases.append(row)
    return dict(board_sha256=sha256(path.read_bytes()).hexdigest(),
                terminals=['P_U22.10','P_J24.1'], layer_order=['F.Cu','In4.Cu','In5.Cu'],
                window_mm=window.bounds, transfer_vias_mm=sites, bore_mm=.30,
                trace_rho_nOhm_m=18., barrel_rho_nOhm_m=20., alpha_per_C=.0041,
                target_milliohms=1., cases=cases)


if __name__ == '__main__':
    print(json.dumps(measure(),indent=2))
