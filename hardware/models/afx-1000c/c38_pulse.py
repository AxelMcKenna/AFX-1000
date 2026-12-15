"""Compare C37 and the C38 evaluation insert during a hypothetical REG5 shunt.
This sensitivity study does not model the internals of the LTC4411.
"""

import argparse
import csv
import json
import math
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

from c37 import backflow

ROOT = Path(__file__).resolve().parent / "c38"
FIELDS = "bank_uF switch_mOhm loop_mOhm active_mA sink_mS inductance_uH bypass_uF".split()
METRICS = "peak_mA returned_uC min_input_V max_input_V max_reclose_mV min_reg_V".split()
MODES = ("C37", "held", "1us", "5us", "20us")


def cases():
    for base in product((50, 108), (85, 135), (100, 500), (5, 124), (100, 400)):
        for lc in product((0.5, 1), (0.5, 1.1, 2.5, 5.17)):
            yield (*base, *lc)


def circuit(case, mode, off, step):
    bank, sw, loop, active, sink, ind, bypass = case
    s = backflow.deck((bank, 125, sw, loop, active, sink), step)
    s = (
        s.replace("numdgt=12", "numdgt=16")
        .replace("5010u", "160u" if sink == 100 else "80u")
        .replace("v(ref) v(uv)", "v(entry)")
    )
    if mode == "C37":
        entry = f"Lwire cable rail {ind}u\nEentry entry 0 rail 0 1"
    else:
        entry = f"""Lwire cable entry {ind}u
C504 entry 0 {bypass}u
Vgate gate 0 pwl(0 1 {off}u 1 {off + 0.05}u 0)
Bchannel entry rail I=(v(entry)-v(rail))*(10*v(gate)+1e-9)"""
    assert "Lwire cable rail 0.5u" in s
    return s.replace("Lwire cable rail 0.5u", entry)


def run(folder, case, mode, off, step):
    (folder / "compare.cir").write_text(circuit(case, mode, off, step))
    p = subprocess.run(
        ["ngspice", "-b", "compare.cir"], cwd=folder, capture_output=True, text=True, timeout=20
    )
    if p.returncode or "aborted" in (p.stdout + p.stderr).lower():
        raise RuntimeError((case, mode, p.stderr[-500:]))
    peak = charge = 0
    minreg = lowest = 10
    highest = 0
    rebound = -10000
    crossing = None
    previous = None
    with (folder / "data").open() as f:
        for line in f:
            t, reg, lim, post, rail, entry = map(float, line.split())
            us = t * 1e6
            if us < 10 - 1e-8:
                continue
            rev = max(0, (lim - reg) * 1e6 / case[1])
            if previous is not None:
                t0, i0 = previous
                dt = us - t0
                assert 0 <= dt <= step + 1e-6, (t0, us, dt, case, mode, off)
                charge += dt * (i0 + rev) / 2000
            else:
                assert abs(us - 10) < 1e-7 and reg > lim
            previous = us, rev
            if crossing is None and rail - entry >= 0.014:
                crossing = math.ceil(us * 1000) / 1000
            peak = max(peak, rev)
            minreg = min(minreg, reg)
            lowest = min(lowest, entry)
            highest = max(highest, entry)
            if us >= off + 0.05:
                rebound = max(rebound, (entry - rail) * 1000)
    assert abs(us - (160 if case[4] == 100 else 80)) < 1e-6 and minreg >= 2.5 and lowest >= 2.6, (
        case,
        mode,
        minreg,
        lowest,
    )
    values = [peak, charge, lowest, highest, rebound if off < 180 else 0, minreg]
    return crossing, [round(x, 5) for x in values]


def simulate(case, step=0.02):
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        _, base = run(p, case, "C37", 190, step)
        crossing, held = run(p, case, "held", 190, step)
        assert crossing is not None and crossing + 20.05 < (160 if case[4] == 100 else 80), (case, crossing)
        rows = [[*case, "C37", 0, *base], [*case, "held", round(crossing - 10, 5), *held]]
        for mode in MODES[2:]:
            _, values = run(p, case, mode, crossing + int(mode[:-2]), step)
            rows.append([*case, mode, round(crossing - 10, 5), *values])
        return rows


def check(spice=False, save=False):
    path = ROOT / "pulse.csv"
    header = FIELDS + ["mode", "cross_us"] + METRICS
    if spice:
        with ThreadPoolExecutor(4) as pool:
            live = [r for batch in pool.map(simulate, cases()) for r in batch]
        if save:
            with path.open("w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(header)
                w.writerows(live)
    with path.open() as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == header
        rows = list(reader)
    for idx, ((case, mode), r) in enumerate(zip(product(cases(), MODES), rows, strict=True)):
        assert tuple(float(r[k]) for k in FIELDS) == case and r["mode"] == mode
        assert (float(r["cross_us"]) > 0) == (mode != "C37")
        if spice:
            for key, v in zip(["cross_us"] + METRICS, live[idx][len(FIELDS) + 1 :], strict=True):
                assert math.isclose(float(r[key]), v, rel_tol=0.003, abs_tol=0.002), (r, key, v)
    results = {}
    for selected, mode in product((False, True), MODES):
        group = [r for r in rows if r["mode"] == mode and (float(r["bypass_uF"]) >= 2.5) == selected]
        mode = ("4u7_" if selected else "1u_") + mode
        results[mode] = dict(
            cases=len(group), possible_reclose=sum(float(r["max_reclose_mV"]) >= 8 for r in group)
        )
        for key in METRICS:
            results[mode][key] = (min if key.startswith("min") else max)(float(r[key]) for r in group)
    for idx, mode in enumerate(MODES[1:], 1):
        group = [
            (rows[i - idx], r)
            for i, r in enumerate(rows)
            if r["mode"] == mode and float(r["bypass_uF"]) >= 2.5
        ]
        summary = results["4u7_" + mode]
        for metric in ("peak_mA", "returned_uC"):
            ratios = [float(row[metric]) / float(original[metric]) for original, row in group]
            summary["worst_ratio_" + metric] = round(max(ratios), 5)
            if mode != "held":
                assert all(v < 1 for v in ratios)
        if mode != "held":
            assert summary["possible_reclose"] == 0 and summary["max_input_V"] < 5.5
    assert results["1u_20us"]["max_input_V"] > 5.5
    assert results["4u7_held"]["worst_ratio_peak_mA"] > 1
    if spice:
        # Repeat the highest rebound and strongest pulse in each timed case at 5 ns.
        for mode in MODES[2:]:
            for key in ("max_reclose_mV", "peak_mA", "returned_uC"):
                row = max((r for r in rows if r["mode"] == mode), key=lambda r: float(r[key]))
                case = tuple(float(row[k]) for k in FIELDS)
                fine = simulate(case, 0.005)[MODES.index(mode)][-len(METRICS) + METRICS.index(key)]
                assert math.isclose(fine, float(row[key]), rel_tol=0.01, abs_tol=0.1), (row, fine)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spice", action="store_true")
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    if not __debug__ or (args.save and not args.spice):
        parser.error("Enable assertions. --save requires --spice")
    print(json.dumps(check(args.spice, args.save), indent=2))
