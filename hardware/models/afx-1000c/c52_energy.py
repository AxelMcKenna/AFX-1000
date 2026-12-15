"""Integrate power in the fault resistor over the 150 ms observation, including the decay tail."""

import csv
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

import c51_fault
import c52_fault
from c37_shop import table

ROOT = c52_fault.ROOT


def cases():
    for module in (c51_fault, c52_fault):
        for case in module.cases():
            if case[1] in ("remote_43", "remote_47", "remote_51") and case[2:4] == (4.55, 108):
                yield case


def run(case):
    module = c51_fault if case[0] == "C51" else c52_fault
    ohms = int(case[1].split("_")[1])
    deck = module.deck(*case).replace(".tran 20u", ".tran 5u")
    deck = deck.replace(
        "\n.end",
        f"""
.meas tran fault_j INTEG par('v(ins)*v(ins)/{ohms}') FROM=.510000001 TO=.66
.meas tran local_end FIND v(ins) AT=.659
.end""",
    )
    result = subprocess.run(["ngspice", "-b"], input=deck, text=True, capture_output=True, check=True)
    assert "aborted" not in (result.stdout + result.stderr).lower()
    metrics = {k: float(v) for k, v in re.findall(r"^(\w+)\s+=\s+([-+0-9.eE]+)", result.stdout, re.M)}
    assert metrics["fault_j"] > 0
    stop = metrics.get("kill_at")
    assert bool(stop) == (metrics["latched"] > 4)
    return dict(
        zip(("revision", "mode", "V", "uF", "trip", "rc", "edge"), case, strict=True),
        cutoff_ms=round((stop - 0.51) * 1000, 5) if stop else "",
        load_mJ=round(metrics["fault_j"] * 1000, 6),
        end_mW=round(metrics["local_end"] ** 2 * 1000 / ohms, 5),
    )


def check(spice=False, save=False):
    path = ROOT / "energy.csv"
    if spice:
        with ThreadPoolExecutor(4) as pool:
            table(path, list(pool.map(run, cases())), save)
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 64
    for case, row in zip(cases(), rows, strict=True):
        assert list(row.values())[:7] == list(map(str, case))
        assert 0 < float(row["load_mJ"]) < 100
        assert bool(row["cutoff_ms"]) == (float(row["end_mW"]) < 1)
    result = {}
    for key in dict.fromkeys((r["revision"], r["mode"]) for r in rows):
        group = [r for r in rows if (r["revision"], r["mode"]) == key]
        result["_".join(key)] = dict(
            cases=len(group),
            trips=sum(bool(r["cutoff_ms"]) for r in group),
            max_load_mJ=max(float(r["load_mJ"]) for r in group),
            max_end_mW=max(float(r["end_mW"]) for r in group),
        )
    return result
