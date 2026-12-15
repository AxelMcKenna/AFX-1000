"""Evaluate the C35 measurement branch with current through both copper sections."""

import itertools
import json

import c22_dc
import c23_power
import c33_fault
import c35_ports
from c35_design import BASE, POWER, ROOT


def check(mesh=False):
    data = c22_dc.copper(mesh, root=ROOT, nets=c35_ports.NETS, flag="--c35")
    data["W"]["ov_pair_ohm"] = c33_fault.DIVIDER
    data["A"] = json.loads((BASE / "c34/copper.json").read_text())["A"]
    timing = json.loads((BASE / "c34/checks.json").read_text())["supply"]["dc"]["timing"]
    result = c23_power.evaluate(data, POWER / "power.kicad_pcb", "C35", timing, fuse_pair=(100, 150))
    cases = {}
    allruns = []
    for f in [150, 200, 290]:
        vals = [
            c22_dc.scenario(data, 4845, c22_dc.feedback()[0], fuse=f, grid=g, limit=l)
            for g, l in itertools.product((0, 1), (None, 0.420, 0.545))
        ]
        allruns.extend(vals)
        cases[f] = round(min(x["insert_margin_mV"] for x in vals), 4)
    assert cases[150] > 20 > cases[200] > 0 > cases[290]
    normal = [r for r in result["cases"].values()]
    assert all(
        4500 < row["local_mV"][key] < 5500
        for row in normal
        if row["input_mV"] >= 4845
        for key in ["amplifier", "overload"]
    )
    allruns.extend(normal)
    shunts = [r["pickup_mOhm"] for r in allruns]
    error = max(abs(r["amplifier_reference_ground_mV"]) for r in allruns)
    assert 0 < min(shunts) < max(shunts) < 1.0 and error < 2
    return dict(
        dc=result,
        insert_margin_mV={str(k): v for k, v in cases.items()},
        max_ground_difference_mV=round(error, 5),
        added_pickup_mOhm=[round(x(shunts), 5) for x in (min, max)],
        max_switched_path_mV=round(max(r["U15_to_J3_mV"] for r in allruns), 5),
    )


if __name__ == "__main__":
    print(json.dumps(check()))
