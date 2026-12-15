"""C40 and C37D monitor comparison on the same C39 forward-only insert model."""

import csv
import itertools
import math
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c29_fault
import c37_fault
from c17_design import write

ROOT = Path(__file__).resolve().parent / "c40"
PATH = ROOT / "trip.csv"
# Outer acceptance bounds. Independently vary monitor and switch corners.
WINDOWS = {"C37D": ((172, 188), (24.67, 37.16)), "C40": ((148.5, 163), (32.35, 40.76))}
LOADS = (22, 25, 27, 28, 30, 33)


def cases():
    for v, c, edge, sense, rc in itertools.product(
        (4.55, 5.45), (50, 108), ("early", "late"), (0, 1), (0, 1)
    ):
        for load in LOADS:
            for revision in WINDOWS:
                yield revision, f"remote_{load}", v, c, sense, rc, edge
            if not sense and not rc:
                yield "disabled", f"remote_{load}", v, c, sense, rc, edge
        for mode in (
            "run_15",
            "run_18",
            "cold_15",
            "brief_15",
            "inrush",
            "full",
            "excess_cap",
            "excess_start",
        ):
            yield "C40", mode, v, c, sense, rc, edge


def deck(rev, mode, v, c, sense, rc, edge):
    remote = mode.startswith("remote_")
    parent = "remote_22" if remote else mode
    s = c37_fault.deck("C37D", parent, v, c, 0.420, edge, revised=True)
    trip, tau = WINDOWS.get(rev, WINDOWS["C40"])
    target = trip[sense] / 1000 if rev != "disabled" else 1.0

    # Hold source, fixture and U15 model constant in all monitor comparisons.
    def replace(a, b):
        nonlocal s
        assert s.count(a) == 1, (a, s.count(a))
        s = s.replace(a, b)

    def line(prefix, new):
        replace(next(x for x in s.splitlines() if x.startswith(prefix)), new)

    replace("C37 ", f"{rev} + C39 ")
    if remote:
        replace("5.026+0*v(trouble)", "4.800+0*v(trouble)")
    replace("MAX v(en) FROM=.60 TO=0.74", "MAX v(en) FROM=.67 TO=0.74")
    if remote:
        r = int(mode.split("_")[1])
        # Start with an almost empty filter. No healthy load credited in parallel.
        line("Bload ", f"Bload ins 0 I=v(ins)*((1-v(trouble))*.0001+v(trouble)/{r})")
    elif mode in ("full", "excess_cap", "excess_start", "inrush"):
        load = 0.158 if mode == "excess_start" else 0.11503
        current = "(.02553+.0895*v(trouble))" if mode == "full" else str(load)
        line("Bload ", f"Bload ins 0 I={current}*min(1,max(0,v(ins)*10))")
    else:
        # K1 and other load currents are omitted behind the diode in connector
        # faults. Include the permanent high-end value of the R57/R58 path.
        replace("Cout post 0 125u", "Rbleed ins 0 8016\nCout post 0 125u")
    # Model W.C35 ahead of R39 and A.C504 ahead of the LTC4411.
    # Combine 55 mOhm shunt + W copper, 500 mOhm cable, connector and hot fuse.
    # Use a short loop for charging, and allow >50 mV U39 drop for fault stress.
    charge = mode in ("inrush", "excess_start", "excess_cap")
    cable = 0.001 if charge else 0.500
    cap = 220 if mode == "excess_cap" else 130
    limit = 0.362 if edge == "early" else 0.456
    line(
        "Cout ",
        f"""C35 limited 0 120n
R39 limited post .055
Rwire post entry {cable}
C504 entry 0 5.17u
Bdiode entry ins I=max(0,(v(entry)-v(ins)-.050)/.020)
Cout ins 0 {cap - 5.17}u""",
    )
    line(
        "Bflow ",
        f"Bflow reg limited I=u(v(reg)-2.5)*u(.5-v(tripped))*min({limit},max(0,(v(reg)-v(limited))/.135))",
    )
    line("Bclip ", f"Bclip clip 0 V=u(v(reg)-2.5)*u(v(reg)-v(limited)-{limit * 0.135})")
    line("Bamps ", "Bamps amps 0 V=max(0,(v(limited)-v(post))/.055)")
    line("R40 ", f"R40 isa avg {309 if rev == 'C37D' else 365}k")
    line("C38 ", f"C38 avg 0 {tau[rc] / (309e6 if rev == 'C37D' else 365e6)}")
    line("Bjudge17 ", f"Bjudge17 cmp17 0 V=u(v(avg)-{target})")
    replace(
        ".meas tran branch_max MAX v(amps)",
        """.meas tran branch_max MAX v(amps)
.meas tran insert_min MIN v(ins) FROM=.480 TO=.505
.meas tran settled FIND v(ins) AT=.74
.meas tran avg_peak MAX v(avg)
.meas tran peak_ins MAX v(ins)
.meas tran j3_steady FIND v(post) AT=.504
.meas tran j3_end FIND v(post) AT=.659
.meas tran avg_end FIND v(avg) AT=.659
.meas tran avg_start FIND v(avg) AT=.509""",
    )
    return s


KEYS = ("revision", "mode", "protected_V", "bank_uF", "trip_corner", "rc_corner", "switch")
VALUES = (
    *c29_fault.VALUES,
    "insert_min",
    "settled",
    "avg_peak",
    "peak_ins",
    "j3_steady",
    "j3_end",
    "avg_end",
    "avg_start",
)


def run(case, step=20, *, generate=deck):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "case.cir"
        text = generate(*case)
        assert text.count(".tran 20u") == 1
        path.write_text(text.replace(".tran 20u", f".tran {step}u"))
        p = subprocess.run(["ngspice", "-b", path], text=True, capture_output=True)
        log = p.stdout + p.stderr
        assert not p.returncode and "aborted" not in log.lower(), (case, log[-1500:])
        row = dict(zip(KEYS, case, strict=True))
        for k in VALUES:
            m = re.search("^" + k + r"\s*=\s*([-0-9.eE+]+)", log, re.M)
            if not m and k != "kill_at":
                raise ValueError((case, k, log[-1300:]))
            row[k] = float(m[1]) if m else 0
        return row


def live():
    with ThreadPoolExecutor(5) as pool:
        return list(pool.map(run, cases()))


def fine_cases():
    for mode in ("remote_27", "remote_28", "remote_30", "inrush", "run_18", "brief_15"):
        for switch in ("early", "late"):
            yield "C40", mode, 5.45, 108, 0 if mode in ("remote_30", "inrush", "brief_15") else 1, 1, switch


def fine():
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(lambda case: run(case, 5), fine_cases()))


def verify(spice=False, save=False):
    from collections import defaultdict

    groups = defaultdict(list)
    raw = {}
    residual = []
    for name, expected, simulate in [("trip.csv", cases, live), ("fine.csv", fine_cases, fine)]:
        path = ROOT / name
        if spice:
            new = simulate()
            if save:
                write(path, new)
        with path.open() as f:
            rows = list(csv.DictReader(f))
        for i, (case, row) in enumerate(zip(expected(), rows, strict=True)):
            assert tuple(row[k] for k in KEYS) == tuple(map(str, case))
            v = {k: float(row[k]) for k in VALUES}
            assert all(math.isfinite(x) for x in v.values())
            if spice:
                assert all(abs(v[k] - new[i][k]) < 1e-6 for k in VALUES)
            rev, mode, _, _, sense, rc, edge = case
            shutdown = v["latched"] > 4
            if name == "fine.csv":
                assert shutdown == (raw[case]["latched"] > 4)
                continue
            assert case not in raw
            raw[case] = v
            assert v["peak"] < 5.5 and v["peak_ins"] < 5.25
            assert shutdown == (v["kill_at"] > 0)
            if shutdown:
                assert v["enable_max"] < 0.4 and v["commanded"] < 0.45
            else:
                assert v["latched"] < 0.1 and v["enable_max"] > 4 and v["commanded"] > 3
            if mode.startswith("remote_"):
                assert v["armed"] > 4 and 0.0004 < v["avg_start"] < 0.001
                assert v["j3_steady"] > 4.79
                load = int(mode.split("_")[1])
                dc = 4750 / (load + 1 / 3 + 0.19 + 0.50 + 0.02)
                limit = 1000 if rev == "disabled" else WINDOWS[rev][0][sense]
                # A sustained 28 ohm load can exceed the upper setting yet
                # still miss the crossing during this finite 150 ms stimulus.
                tau = WINDOWS.get(rev, WINDOWS["C40"])[1][rc]
                end = dc + (1000 * v["avg_start"] - dc) * math.exp(-150 / tau)
                assert shutdown == (end > limit), (case, end, limit)
                if shutdown:
                    assert 0.51 < v["kill_at"] < 0.66
                    if v["final_insert"] >= 0.15 or v["settled"] >= 0.1:
                        # With only ~6 ms before the 30 ohm fault disappears,
                        # the latch can set while both capacitors retain charge.
                        assert rev == "C40" and load == 30 and v["kill_at"] > 0.65
                        residual.append(v["settled"])
                else:
                    assert v["settled"] > 4.7 and v["j3_end"] > 4.6
            if mode in ("inrush", "full", "brief_15"):
                assert not shutdown and v["settled"] > 5 and v["timer_peak"] < 0.003
            if mode in ("run_15", "run_18", "cold_15"):
                assert shutdown and v["final_insert"] < 0.1
                if mode != "cold_15":
                    assert 0.51 < v["kill_at"] < 0.55
            groups[rev + "_" + mode].append(v)
    assert len(raw) == 688 and len(residual) == 8
    results = {}
    for name, grp in groups.items():
        start = 0.51 if "_remote_" in name or "_run_" in name else 0
        times = [round((v["kill_at"] - start) * 1000, 4) for v in grp if v["kill_at"]]
        results[name] = dict(
            cases=len(grp),
            latched=len(times),
            kill_ms=[min(times), max(times)] if times else [],
            max_timer_ms=round(max(v["timer_peak"] for v in grp) * 1000, 5),
            max_insert_at_740ms_V=round(max(v["settled"] for v in grp), 5),
        )
    assert results["C40_excess_cap"]["latched"] == 16 and results["C40_excess_start"]["latched"] == 24

    def delta(key):
        return max(abs(raw[c][key] - float(r[key])) for c, r in zip(fine_cases(), rows, strict=True))

    assert delta("kill_at") < 0.0001 and delta("timer_peak") < 0.0001
    return dict(
        simulations=len(raw),
        remote_residual_cases=len(residual),
        remote_residual_max_V=max(residual),
        fine_cases=len(rows),
        max_kill_delta_us=round(delta("kill_at") * 1e6, 4),
        max_timer_delta_us=round(delta("timer_peak") * 1e6, 4),
        groups=results,
    )
