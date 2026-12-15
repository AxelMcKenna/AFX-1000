"""Peak display feed current for arbitrary bounded LED activity after the rails settle."""

import csv
import itertools
import re
import subprocess
import tempfile
from pathlib import Path

import c48_power
import numpy as np
from c37_shop import table

ROOT = Path(__file__).resolve().parent / "c49"
FIELDS = (
    "layout grid contact_mOhm lead_nH bulk_uF esr_mOhm esl_nH local_uF trace_nH extra_source_mOhm".split()
)
NOMINAL = 16 * 15
STRESS = NOMINAL * 1.10
OTHER = 30


def cases():
    return itertools.product(
        ("C48B", "cord"),
        (0, 1),
        (10, 20),
        (100, 300, 600),
        (376, 470, 564),
        (20, 56, 120),
        (10, 30),
        (6, 12, 24),
        (20, 60, 120),
        (0, 100, 150),
    )


def network(case, tree):
    layout, _, contact, lead, bulk, esr, esl, local, board, source = case
    common, tap, trace = tree
    wire = 8 + 0.060 * sum(c48_power.LAYOUTS[layout])
    return (
        (wire + common + 2 * contact + source) / 1000,
        lead / 1000,
        (esr + tap) / 1000,
        esl / 1000,
        bulk,
        trace / 1000,
        board / 1000,
        local,
    )


def transfer(case, tree):
    # Multiply each impedance by s. R in ohms, L in uH, C in uF, t in us.
    rw, lw, rb, lb, cb, rt, lt, cl = network(case, tree)
    wire = np.array([lw, rw, 0])
    bulk = np.array([lb, rb, 1 / cb])
    trace = np.array([lt, rt, 0])
    local = np.array([0.002, 0.010, 1 / cl])
    num = np.convolve(bulk, local)
    den = np.convolve(local + trace, wire + bulk) + np.convolve(wire, bulk)
    poles = np.roots(den)
    assert np.all(poles.real < 0)
    residues = np.polyval(num, poles) / np.polyval(np.polyder(den), poles)
    direct = num[0] / den[0]
    assert abs(direct - np.sum(residues / poles) - 1) < 1e-9
    if case[-1] == 0:
        freq = c48_power.JW * 1e-6
        response = np.polyval(num, freq) / np.polyval(den, freq)
        assert np.allclose(response, c48_power.transfer(case[0], tree, *case[2:-1])[0], atol=1e-10, rtol=0)
    return poles, residues, direct


def bound(poles, residues, direct):
    # If 0 <= LED(t) <= A, the feed is at most A times the positive
    # impulse area, including the instantaneous term. Endpoints enclose
    # positive linear interpolation. The L1 error per interval is bounded
    # by dt^2/8 times the integral of |h''| (linear Green function).
    decay = -poles.real
    area = np.abs(residues) / decay
    total, err = direct, 0
    start = 0.0
    for end, step in ((1, 0.005), (10, 0.025), (100, 0.1), (1000, 0.5), (5000, 5)):
        t = np.linspace(start, end, round((end - start) / step) + 1)
        sample = np.maximum(0, (residues @ np.exp(poles[:, None] * t)).real)
        total += step * (sample.sum() - (sample[0] + sample[-1]) / 2)
        err += step**2 / 8 * np.sum(area * abs(poles) ** 2 * (np.exp(-decay * start) - np.exp(-decay * end)))
        start = end
    tail = np.sum(area * np.exp(-decay * start))
    assert tail < 1e-9
    return total + err + tail, err + tail


def study(save=False):
    trees = [c48_power.copper("c48", "P", i) for i in (0, 1)]
    records = {}
    for case in cases():
        key = case[0], case[-1]
        factor, error = bound(*transfer(case, trees[case[1]]))
        row = records.setdefault(key, dict(n=0, worst=0, max_error=0))
        row["n"] += 1
        row["max_error"] = max(row["max_error"], error)
        if factor > row["worst"]:
            row.update(worst=factor, case=case)
    results = []
    for row in records.values():
        peak = row["worst"]
        results.append(
            dict(
                **dict(zip(FIELDS, row["case"], strict=True)),
                configurations=row["n"],
                gain=round(peak, 6),
                integration_allowance=round(row["max_error"], 6),
                nominal_mA=round(peak * NOMINAL + OTHER, 3),
                stress_mA=round(peak * STRESS + OTHER, 3),
                margin_mA=round(350 - peak * STRESS - OTHER, 3),
            )
        )
    table(ROOT / "display-peaks.csv", results, save)
    return results


def simulate(case):
    """Drive the network with a stress waveform chosen from its impulse response."""
    tree = c48_power.copper("c48", "P", case[1])
    poles, residues, direct = transfer(case, tree)
    limit, _ = bound(poles, residues, direct)
    # Convolution reverses time. Drive the sinks hard for every positive lobe
    # leading up to 1 ms and leave them off for the negative lobes.
    time = np.arange(0, 1000.001, 0.005)
    active = (residues @ np.exp(poles[:, None] * (1000 - time))).real > 0
    active[-1] = True
    points = ["0 0"]
    value = 0
    for i in np.flatnonzero(np.diff(active, prepend=False)):
        t = max(0.001, time[i] - 0.004)
        points.append(f"{t:.6f}u {value}m")
        value = STRESS if active[i] else 0
        points.append(f"{t + 0.004:.6f}u {value}m")
    rw, lw, rb, lb, cb, rt, lt, cl = network(case, tree)
    text = f"""C49 display feed at steady voltage, artificial bounded input
Vstar star 0 DC 5.1
Rwire star a {rw}
Lwire a junction {lw}u
Rbulk junction b {rb}
Lbulk b c {lb}u
Cbulk c 0 {cb}u
Rtrace junction d {rt}
Ltrace d led {lt}u
Rlocal led e .010
Llocal e f 2n
Clocal f 0 {cl}u
Iother led 0 {OTHER}m
Iled led 0 PWL({" ".join(points)})
.options reltol=1e-6
.control
set numdgt=12
tran 20n 1002u 0 20n
let feed = -1000*i(Vstar)
meas tran peak max feed
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "display.cir"
        path.write_text(text)
        result = subprocess.run(["ngspice", "-b", path], text=True, check=True, capture_output=True)
    assert "aborted" not in (result.stdout + result.stderr).lower()
    peak = float(re.search(r"^peak\s*=\s*([\d.e+-]+)", result.stdout, re.M)[1])
    assert 0 <= limit * STRESS + OTHER - peak < 1, (case, limit * STRESS + OTHER, peak)
    return round(peak, 3)


def verify(save=False, spice=False):
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "matrix-protocol"
        source = ROOT.parent / "c09/firmware/protocol.cpp"
        subprocess.run(["c++", "-std=c++20", "-Wall", "-Wextra", "-Werror", source, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    # Match the 16 active sinks and the physical panel driver.
    with (ROOT.parent / "c48/controller/bom.csv").open() as f:
        assert any(r[:2] == ["U1", "LP5866RKPR"] for r in csv.reader(f))
    assert NOMINAL == 16 * 15
    results = study(save)
    assert sum(r["configurations"] for r in results) == 11664
    assert min(r["margin_mA"] for r in results) > 40
    if spice:
        samples = []
        for r in results:
            case = tuple(r[field] for field in FIELDS)
            samples.append(
                dict(
                    layout=case[0],
                    extra_source_mOhm=case[-1],
                    stress_mA=r["stress_mA"],
                    spice_mA=simulate(case),
                )
            )
        table(ROOT / "display-spice.csv", samples, save)
    with (ROOT / "display-spice.csv").open() as f:
        for r, test in zip(results, csv.DictReader(f), strict=True):
            assert r["layout"] == test["layout"] and r["extra_source_mOhm"] == int(test["extra_source_mOhm"])
            assert r["stress_mA"] == float(test["stress_mA"])
            assert 0 <= r["stress_mA"] - float(test["spice_mA"]) < 1
    return dict(
        cases=sum(r["configurations"] for r in results),
        peak_screen_mA=float(max(r["stress_mA"] for r in results)),
        budget_mA=350,
        assumption_mA_per_sink=STRESS / 16,
        other_mA=OTHER,
    )
