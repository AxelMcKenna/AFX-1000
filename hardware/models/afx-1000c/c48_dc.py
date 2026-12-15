"""C48B DC load screen. Eliminate only the unloaded capacitor ports for steady state."""

import json

import c46_dc as dc
import c47_ports
import c48_ports
import numpy as np
from c21_dc import NETS, resistance
from c47_bundle import STEP
from c48_design import BASE, ROOT


def panel_network(mesh=False):
    stored = json.loads((ROOT / "copper.json").read_text())
    if mesh:
        assert dc.extract(c48_ports, "--c48") == stored
    panel = stored["P"]
    assert panel["sha256"] == dc.identity("P", c48_ports)
    loop = np.zeros(2)
    for name, rows in panel["nets"].items():
        key = "P." + name
        for i, (pitch, r) in enumerate(zip(dc.pitches(name), rows, strict=True)):
            assert r["pitch"] == pitch and r["ports"] == c48_ports.NETS[key].split()
            z = np.array(r["mOhm"])
            assert z.shape == (len(r["ports"]) - 1,) * 2
            assert np.allclose(z, z.T) and min(np.linalg.eigvalsh(z)) > 0
            if name != "VIN5":
                currents = np.zeros(len(z))
                currents[-1] = 1
                if name == "GND":
                    currents[r["ports"].index("J4.4") - 1] = -1
                loop[i] += currents @ z @ currents
                r["ports"].pop()
                r["mOhm"] = z[:-1, :-1].tolist()
            assert r["ports"] == NETS[key].split()
    assert len(panel["nets"]) == 3 and 0 < min(loop) <= max(loop) < 15
    return panel, loop


def check(save=False, mesh=False):
    panel, loop = panel_network(mesh)
    report = dc.check(save, BASE / "c47", c47_ports, panel=panel, output=ROOT)
    report["J4_to_C26_loop_mOhm"] = loop.round(4).tolist()
    lengths = [170 - STEP * i for i in range(4)]
    assert lengths == [170, 161, 152, 143]
    output = ROOT / "staggered"
    if save:
        output.mkdir(exist_ok=True)
    trial = dc.check(save, BASE / "c47", c47_ports, panel=dict(panel, J4_mm=lengths), output=output)
    trial.update(
        J4_mm=lengths, lead_mOhm_at_20mOhm_contact=[round(resistance((n, 22, 1), 20), 2) for n in lengths]
    )
    assert (ROOT / "display.csv").read_bytes() != (output / "display.csv").read_bytes()
    report["staggered_trial"] = trial
    return report
