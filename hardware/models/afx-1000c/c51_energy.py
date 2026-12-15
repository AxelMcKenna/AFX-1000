"""Separate U15 branch interruption from the later UV shutdown on a cold 15 ohm fault."""

import csv
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c50_fault
import c51_fault
from c37_shop import table

ROOT = Path(__file__).resolve().parent / "c51"
METRICS = """
.meas tran start_at WHEN v(amps)=.10 RISE=1
.meas tran cut_at WHEN v(amps)=.10 FALL=LAST
.meas tran load_j INTEG par('v(post)*v(post)/15') FROM=0 TO=.75
.meas tran pass_j INTEG par('max(0,v(reg)-v(limited))*max(0,v(amps))') FROM=0 TO=.75
.meas tran after_a MAX v(amps) FROM=.08 TO=.74
"""


def run(case):
    module = c51_fault if case[0] == "C51" else c50_fault
    deck = module.deck(*case).replace(".tran 20u", ".tran 5u").replace("\n.end", METRICS + "\n.end")
    result = subprocess.run(["ngspice", "-b"], input=deck, text=True, capture_output=True, check=True)
    assert "aborted" not in (result.stdout + result.stderr).lower()
    nums = {k: float(v) for k, v in re.findall(r"^(\w+)\s+=\s+([-+0-9.eE]+)", result.stdout, re.M)}
    return dict(
        zip(("rev", "mode", "V", "uF", "trip", "rc", "edge"), case, strict=True),
        flow_ms=round(1000 * (nums["cut_at"] - nums["start_at"]), 6),
        cutoff_ms=nums["cut_at"] * 1000,
        shutdown_ms=nums["kill_at"] * 1000,
        load_mJ=nums["load_j"] * 1000,
        pass_proxy_mJ=nums["pass_j"] * 1000,
        after80_mA=nums["after_a"] * 1000,
    )


def check(spice=False, save=False):
    cases = [case for f in (c50_fault, c51_fault) for case in f.cases() if case[1] == "cold_15"]
    path = ROOT / "energy.csv"
    if spice:
        with ThreadPoolExecutor(4) as pool:
            table(path, list(pool.map(run, cases)), save)
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(cases) == 128
    for case, row in zip(cases, rows, strict=True):
        assert list(row.values())[:7] == list(map(str, case))
        assert 0 < float(row["flow_ms"]) < 20 and float(row["cutoff_ms"]) < 80 < float(row["shutdown_ms"])
        assert 0 <= float(row["after80_mA"]) < 1
    return {
        rev: {k: round(max(float(r[k]) for r in rows if r["rev"] == rev), 6) for k in list(rows[0])[7:]}
        for rev in ["C50", "C51"]
    }
