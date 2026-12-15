"""Continuous fault injection on the isolated C24 timing network."""

import csv
import itertools
import re
import subprocess
import tempfile
from pathlib import Path

from c17_design import write
from c24_design import ROOT
from c24_power import ERROR, timing


def settings():
    return itertools.product(("fast", "slow"), (4.50, 4.85, 5.10, 5.40), (4.15, 5.17), (0, 100, 460, 780))


def deck(edge, voltage, uf, change_ms):
    fast = edge == "fast"
    # Fault is asserted at 10 ms after the DC operating point. Model worst
    # signed bias and FAULT leakage and compare at the specified input offset.
    step = change_ms / 1000 + 0.010
    before = voltage + 0.1 * fast
    after = voltage + 0.1 * (not fast)
    if not change_ms:
        after = before
    return f"""C24 continuous fault. Comparator decision from differential margin.
Vstart star 0 PWL(0 {before} {step} {before} {step + 0.00001} {after})
Vdrive drive 0 PWL(0 0 .009999 0 .010 1)
Vlow low 0 {0 if fast else 0.179}
Sfault warn low drive 0 sw
.model sw sw(ron=1 roff=1e12 vt=0.5 vh=0.1)
Rpull star warn 10.15k
Iflag warn 0 {1 if fast else -1}u
Rtiming warn hold {98500 if fast else 101500}
Ctiming star hold {uf}u
Rprotect hold tin 2233
Iinput tin 0 {1 if fast else -1}u
Rtop star tref {98500 if fast else 101500}
Rbottom tref 0 {36573 if fast else 36427}
Bmargin margin 0 V=v(tin)-v(tref)-({ERROR if fast else -ERROR})
.tran 0.1m 1.1
.meas tran trip WHEN v(margin)=0 FALL=1
.end
"""


def simulate():
    results = []
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "fault.cir"
        for setting in settings():
            path.write_text(deck(*setting))
            log = subprocess.check_output(["ngspice", "-b", path], text=True, stderr=subprocess.STDOUT)
            match = re.search(r"^trip\s*=\s*([0-9.eE+-]+)", log, re.M)
            if not match:
                raise ValueError(log[-1000:])
            elapsed = round(float(match[1]) * 1000 - 10, 5)
            results.append(
                dict(zip(("edge", "base_V", "C11_uF", "step_ms", "decision_ms"), (*setting, elapsed)))
            )
    return results


def check(spice=False, save=False):
    path = ROOT / "fault.csv"
    if spice:
        live = simulate()
        if save:
            write(path, live)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    delay = []
    for i, (r, params) in enumerate(zip(rows, settings(), strict=True)):
        assert (r["edge"], float(r["base_V"]), float(r["C11_uF"]), int(r["step_ms"])) == params
        ms = float(r["decision_ms"])
        assert timing()["early_ms"] <= ms <= timing()["late_ms"] - 12
        if spice:
            assert abs(ms - live[i]["decision_ms"]) < 0.01
        delay.append(ms)
    return dict(cases=len(delay), earliest_decision_ms=min(delay), latest_decision_ms=max(delay))


if __name__ == "__main__":
    print(check(True, True))
