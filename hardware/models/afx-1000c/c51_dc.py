"""Re-extract W supply paths and repeat C49's simultaneous load test."""

import json
from types import SimpleNamespace

import c46_dc as dc
import c48_source
import c51_ports as layout
from c37_shop import table
from c49_fault import MAX_MA, MIN_MA

ROOT = dc.BASE / "c51"


def check(save=False, mesh=False):
    path = ROOT / "copper.json"
    if mesh:
        power = SimpleNamespace(
            BOARDS={"W": layout.BOARDS["W"]},
            NETS={k: v for k, v in layout.NETS.items() if k.startswith("W.")},
        )
        data = dc.extract(power, "--c51")
        data["A"] = json.loads((dc.BASE / "c47/copper.json").read_text())["A"]
        if save:
            path.write_text(json.dumps(data, indent=2) + "\n")
        assert data == json.loads(path.read_text())
    data = dc.circuits(ROOT, layout)
    data["P"], _ = c48_source.panel_network()
    sweep = c48_source.overlap(data, (MIN_MA, MAX_MA))
    table(ROOT / "overlap.csv", sweep, save)
    return sweep[-1]
