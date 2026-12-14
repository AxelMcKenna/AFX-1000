"""C11 regression and first-order electrical bounds. No hardware access."""

import json
import math
import subprocess
import tempfile
from pathlib import Path

import verify_c07 as base
import verify_c10 as panel
from c09_mechanical import keys, leds
from c10_controller import mounts
from c11_costs import lots, totals
from c11_power import ROOT, build


def harness(nets):
    # Panel, insert and power contracts have separate naming domains.
    ends = {"W": nets}
    for key, file in [("P", "c10/controller"), ("A", "c08/audio")]:
        ends[key] = {
            p["ref"]: {q["number"]: q["net"] for q in p["pins"]}
            for p in json.loads((ROOT.parent / file / "components.json").read_text())
        }
    seen = set()
    wires = panel.rows(ROOT / "harness.csv")
    for w in wires:
        source, a, target, b, name = w.values()
        module, j = source.split(".")
        dest, k = target.split(".")
        assert ends[module][j][a] == name
        receiving = {
            "D13": "HEARTBEAT",
            "D26": "DSP_READY",
            "D28": "RELAY_PERMISSION",
            "D14": "SEND",
            "STAR5": "VIN5",
            "LINE24": "VIN24",
        }.get(name, name)
        if target == "W.J4" and name != "GND":
            receiving = "STAR5"
        assert ends[dest][k][b] == receiving
        for pin in [(source, a), (target, b)]:
            assert pin not in seen
            seen.add(pin)
    assert ("P.J6", "4", "A.J_BP2", "4", "D14") in [tuple(r.values()) for r in wires]
    assert len(wires) == 21 and ("W.J24", "2") not in seen
    assert [r["signal"] for r in wires[:17]] == [r["net"] for r in panel.rows(ROOT.parent / "c10/loom.csv")]
    assert all(r["pin"] == r["target_pin"] for r in wires[:17])
    assert all(r["to"] == "W.J4" for r in wires if r["from"] == "P.J4")


def margins(parts, nets):
    def v(r):
        return base.number(parts[r].findtext("value"))

    for ref, pins in {
        "J1": "CC1 CC2 USB5 USB5 GND GND GND",
        "F1": "USB5 FUSED",
        "Q1": "PROTECTED PROTECTED PROTECTED GND FUSED FUSED FUSED FUSED",
        "U1": "PROTECTED PROTECTED ON PROTECTED GND CT STAR5 STAR5 GND",
        "U2": "STAR5 GND BOOST_EN FAULT_N ILIM BOOST5",
        "A1": "BOOST5 GND RAW24",
        "R6": "RAW24 MID24",
        "R7": "MID24 LINE24",
        "C8": "MID24 GND",
        "U3": "READY TRIP OK OK CLEAR_N TRIP GND STOP OK READY BOOST_EN STOP STOP STAR5",
        "R8": "STAR5 DELAY",
        "C10": "DELAY GND",
        "R10": "FAULT_N HOLD",
        "C11": "STAR5 HOLD",
        "R13": "DELAY READY",
        "R14": "HOLD CLEAR_N",
        "R5": "ILIM GND",
        "C3": "CT GND",
    }.items():
        nums = "A5 B5 A9 B9 A12 B12 S1".split() if ref == "J1" else map(str, range(1, len(pins.split()) + 1))
        assert [nets[ref][n] for n in nums] == pins.split(), ref
    assert v("R1") == v("R2") == 5100 and v("R5") == 49900 and v("C3") == 1e-8
    assert parts["U2"].findtext("value") == "TPS2553DBVR"
    # Solve the cross-coupled NAND pair to equilibrium at each input transition.
    ok, trip = False, True
    for ready, clear, enabled in [(0, 1, 0), (1, 1, 1), (1, 0, 0), (1, 1, 0), (0, 1, 0), (1, 1, 1)]:
        for _ in range(4):
            ok = not (ready and trip)
            trip = not (ok and clear)
        assert (ok and ready) == enabled and ok != trip
    # Worst static screens, assuming 4.75 V locally on each 5 V branch.
    i24 = 0.020 + 24.96 / (v("R12") * 0.99)
    boost = 24.96 * i24 / (0.7 * 4.75)
    total = 1.5 + boost
    line = 23.04 - 0.6 - 1.01 * (i24 * v("R6") + 0.020 * v("R7"))
    assert total < 2 and boost < 0.475 and line > 22
    # HC132 thresholds from TI at 4.5/6 V, effective timing C assumed 65..110%.
    early = -v("R8") * 0.99 * v("C10") * 0.65 * math.log(1 - 0.34)
    late = -v("R8") * 1.01 * v("C10") * 1.1 * math.log(1 - 0.70)
    first = -v("R10") * 0.99 * v("C11") * 0.65 * math.log(0.55)
    last = -v("R10") * 1.01 * v("C11") * 1.1 * math.log(0.20)
    energy = 0.5 * (v("C8") + 47e-6) * 1.2 * 24.96**2
    ideal = energy / (0.475 * 4.75 * 0.7 - i24 * 24.96)
    assert ideal < first and late + ideal < 7.5
    result = dict(
        input_A=total,
        boost_A=boost,
        min_A24_V=line,
        allowed_total_drop_V=5.1 - 4.75,
        run_delay_min_ms=1000 * early,
        run_delay_max_ms=1000 * late,
        fault_filter_min_ms=1000 * first,
        fault_filter_max_ms=1000 * last,
        filter_max_J=energy,
        ideal_charge_ms=1000 * ideal,
        bleed_seconds_to_1V=v("R12") * 1.01 * v("C8") * 1.2 * math.log(24.96),
    )
    return {k: round(x, 5) for k, x in result.items()}


def verify(tmp):
    panel.check(tmp)
    base.ROOT = ROOT
    parts, nets = base.check("power", "power", build(), tmp)
    harness(nets)
    screen = margins(parts, nets)
    assert json.loads((ROOT / "cost-check.json").read_text()) == json.loads(totals(lots()))
    assert panel.rows(ROOT / "orders.csv") == [{k: str(v) for k, v in row.items()} for row in lots()]
    assert json.loads(totals(lots()))["total"] < 650
    assert min(math.dist(x, y) for x in keys for y in keys if x != y) >= 13
    assert min(math.dist(x, y) for x in keys for y in leds.values()) > 5.7 + 1.975
    assert min(math.dist(x, y) for x in keys for y in mounts) > 5.7 + 3.3
    assert (ROOT / "mechanical/legends.svg").read_text().count(' r="5"') >= 29
    audit = json.loads(subprocess.check_output(["/usr/bin/python3", ROOT / "inspect_pcb.py", tmp], text=True))
    return dict(
        boards=audit,
        harness_conductors=21,
        estimated_nzd=json.loads(totals(lots()))["total"],
        analytical_only=screen,
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        print(json.dumps(verify(Path(d)), indent=2))
