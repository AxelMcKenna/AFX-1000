"""Re-extract C54 copper. Reduce the paired U19 power lands to a single series feed."""

import json
from types import SimpleNamespace

import c46_dc as dc
import c48_source
import c53_dc
import c54_ports as layout
import numpy as np
from c37_shop import table
from c53.startup.network import matrix
from c53.startup.stage.gate import gate

ROOT = dc.BASE / "c54"


def extract(save):
    power = SimpleNamespace(
        BOARDS={"W": layout.BOARDS["W"]}, NETS={k: v for k, v in layout.NETS.items() if k.startswith("W.")}
    )
    data = dc.extract(power, "--c54")
    data["A"] = json.loads((dc.BASE / "c47/copper.json").read_text())["A"]
    path = ROOT / "copper.json"
    if save:
        path.write_text(json.dumps(data, indent=2) + "\n")
    assert data == json.loads(path.read_text())


def reduce_feed(data, ron):
    # Inject halves through both IN pads and withdraw halves from both OUT pads.
    # Port voltage is the corresponding average. This preserves total I*V.
    nets = data["W"]["nets"]
    path = []
    for up, out in zip(nets["STAR5"], nets["VIN_SEED"], strict=True):
        assert out["ports"] == ["J4.1", "U19.9", "U19.10"]
        n = up["ports"].index("U19.1")
        assert up["ports"][n + 1] == "U19.2"
        m = np.array(up["mOhm"])
        transform = np.delete(np.eye(len(m)), n, axis=1)
        transform[n - 1 : n + 1, n - 1] = 0.5
        assert np.all(transform.sum(axis=0) == 1)
        reduced = transform.T @ m @ transform
        extra = np.array(out["mOhm"]).mean()
        reduced[n - 1, n - 1] += ron + extra
        up["ports"][n : n + 2] = ["J4.1"]
        up["mOhm"] = reduced.tolist()
        assert np.min(np.linalg.eigvalsh(reduced)) > 0
        path.append(round(float(extra), 5))
    return path


def check(save=False):
    data = dc.circuits(ROOT, layout)
    data["P"], _ = c48_source.panel_network()
    data["W"].update(reference_A=0.000381, divider_A=0.000135, divider_fraction=6190 / 18790)
    out = reduce_feed(data, 40)
    early = dict(data, P=json.loads((dc.BASE / "c48/copper.json").read_text())["P"])
    r = [matrix(early, g, c)[0, 0] for g in (0, 1) for c in (0, 10, 20)]
    sweep = c48_source.overlap(data, (c53_dc.MIN_MA, c53_dc.MAX_MA))
    table(ROOT / "overlap.csv", sweep, save)
    readings = []
    offsets = c53_dc.offsets(data, readings=readings)
    minima = {
        key: round(float(min(v[key] for v in readings)), 4)
        for key in ("Seed", "VLED", "VCC", "boost", "seed_bias", "regulator")
    }
    assert len(readings) == 192 and minima["Seed"] > 4250 and minima["boost"] > 4450
    assert min(r) - 40 > 60 and max(r) < 140
    assert minima["seed_bias"] > 4500
    ab = 129.645 / (499 * 0.995)
    af = 129.645 / (309 * 0.995)
    bound = offsets["ref"] * (1 + ab + af) + offsets["bottom"] * ab + offsets["low"] * af + offsets["feed"]
    static = gate(False, False)["static"]
    margin = (static["rise_V"][0] - 4.05) * 1000 - bound
    assert margin > 0
    return dict(
        cases=len(readings),
        minimum_mV=minima,
        output_copper_mOhm=out,
        ron_mOhm=40,
        seed_path_mOhm=[round(float(f(r)), 4) for f in (min, max)],
        overlap=sweep[-1],
        layout_mV=offsets,
        copper_bound_mV=round(bound, 5),
        rise_margin_mV=round(margin, 5),
    )


if __name__ == "__main__":
    print(check(True))
