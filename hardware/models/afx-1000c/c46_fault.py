"""C45 fixture with C46 bleeds, entry monitor and connector overloads."""

import csv
import itertools
import math
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import c40_fault
import c45_fault
from c17_design import write
from c46_design import ROOT

MODES = (
    "remote_33",
    "remote_34",
    "remote_36",
    "remote_39",
    "remote_43",
    "idle_15",
    "idle_18",
    "brief_15",
    "stress_15",
    "inrush",
    "full",
    "cold_15",
)


def cases():
    for v, c, edge, trip, rc in itertools.product((4.55, 5.45), (50, 108), ("early", "late"), (0, 1), (0, 1)):
        for mode in MODES:
            yield "C46", mode, v, c, trip, rc, edge


def fine():
    for mode, edge, trip in itertools.product(
        ("remote_34", "remote_36", "brief_15", "inrush", "idle_18"), ("early", "late"), (0, 1)
    ):
        yield "C46", mode, 5.45, 108, trip, int(mode.startswith("remote")), edge


def deck(rev, mode, v, c, trip, rc, edge):
    parent = "brief_15" if mode == "stress_15" else mode
    s = c45_fault.deck("C45", parent, v, c, trip, rc, edge)
    # High resistance for delayed clearing. Low resistance for unwanted trips.
    r = 1.002 if mode.startswith(("remote", "idle", "cold")) else 0.998
    # The 25.5 mA electronics envelope already covers the existing U26
    # divider. Add R57/R58 explicitly only in near-empty or fault fixtures.
    if mode == "brief_15":
        assert "(1-v(trouble))*.02" in s
        s = s.replace("(1-v(trouble))*.02", "(1-v(trouble))*.017")
    if mode == "full":
        s = s.replace(".0695*v(trouble)", ".063*v(trouble)")
    if mode == "inrush":
        s = s.replace("0.09503*", "0.08853*")
    if mode.startswith("remote"):
        s = s.replace("C504 entry", "Rbleed ins 0 8016\nC504 entry")
    s = s.replace(
        "C504 entry",
        f"""R542 entry 0 {1500 * r}
R60 entry monitor 4990
R501 monitor 0 3010
R500 ins 0 {2670 * r}
C504 entry""",
    )
    assert s.count("R542 entry") == 1
    return s.replace("C45 + C44 ", "C45 + C46 ")


def sweep(factory, step):
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(lambda case: c40_fault.run(case, step, generate=deck), factory()))


SWEEPS = (("trip.csv", cases, 20), ("fine.csv", fine, 5))


def verify(spice=False, save=False):
    return validate(ROOT, SWEEPS, sweep, spice, save, 384, 20)


def validate(
    root, sweeps, runner, spice, save, count, fine_count, *, thresholds=(c45_fault.LOW, c45_fault.HIGH)
):
    groups = defaultdict(list)
    raw = {}
    shifts = []
    for name, gen, step in sweeps:
        path = root / name
        if spice:
            fresh = runner(gen, step)
            if save:
                write(path, fresh)
        with path.open() as f:
            data = list(csv.DictReader(f))
        for i, (case, row) in enumerate(zip(gen(), data, strict=True)):
            assert tuple(row[k] for k in c40_fault.KEYS) == tuple(map(str, case))
            v = {k: float(row[k]) for k in c40_fault.VALUES}
            assert all(map(math.isfinite, v.values()))
            if spice:
                assert all(abs(fresh[i][k] - v[k]) < 1e-6 for k in v)
            rev, mode, _, _, trip, rc, edge = case
            latch = v["kill_at"] > 0
            assert latch == (v["latched"] > 4) and v["peak"] < 5.5 and v["peak_ins"] < 5.25
            if latch:
                assert v["enable_max"] < 0.4 and v["commanded"] < 0.45
            else:
                assert v["latched"] < 0.1 and v["enable_max"] > 4 and v["commanded"] > 3
            if step == 5:
                assert latch == (raw[case]["kill_at"] > 0)
                shifts.append(max(abs(raw[case][k] - v[k]) * 1e6 for k in ("kill_at", "timer_peak")))
                continue
            raw[case] = v
            if mode.startswith("remote_"):
                # Independent DC solution with pre- and post-diode shunt paths.
                path_r = 1 / 3 + 0.135 + 0.055 + 0.50
                local = 1 / (1 / int(mode.split("_")[1]) + 1 / 8016 + 1 / (2670 * 1.002)) + 0.020
                entry = (4.8 / path_r + 0.05 / local) / (
                    1 / path_r + 1 / local + 1 / (1500 * 1.002) + 1 / 8000
                )
                dc = (4.8 - entry) / path_r
                tau = (c45_fault.FAST, c45_fault.SLOW)[rc]
                end = dc + (v["avg_start"] - dc) * math.exp(-150 / tau)
                target = thresholds[trip] / 1000
                assert (end > target) == latch, (case, end)
                if latch:
                    expected = tau * math.log((dc - v["avg_start"]) / (dc - target))
                    assert abs((v["kill_at"] - 0.51) * 1000 - expected) < 1
            elif rev == "C52" and mode == "brief_15":
                assert v["timer_peak"] < 0.003
                if edge.endswith("_lo"):
                    assert latch
                if not latch:
                    assert v["avg_peak"] < thresholds[trip] / 1000
            elif rev in ("C49", "C50", "C51") and mode == "brief_15":
                assert latch == edge.endswith("_lo")
                assert v["timer_peak"] < 0.003 and v["avg_peak"] < thresholds[0] / 1000
            elif mode in ("inrush", "full", "brief_15"):
                assert not latch and v["timer_peak"] < 0.003 and v["avg_peak"] < thresholds[0] / 1000
            elif mode != "stress_15":
                assert latch
            groups[mode].append(v)
    assert len(raw) == count and len(shifts) == fine_count and max(shifts) < 50
    report = {}
    for mode, rows in groups.items():
        onset = 0 if mode in ("inrush", "full", "cold_15") else 0.51
        before = sum(0 < r["kill_at"] < onset for r in rows)
        if before:
            assert {case[0] for case in raw} == {"C52"} and mode == "stress_15" and before == len(rows)
        times = [
            round(1000 * (r["kill_at"] - onset), 4) for r in rows if r["kill_at"] and r["kill_at"] >= onset
        ]
        report[mode] = dict(
            cases=len(rows),
            latched=len(times) + before,
            kill_ms=[min(times), max(times)] if times else [],
            max_timer_ms=round(1000 * max(r["timer_peak"] for r in rows), 5),
            max_end_V=max(r["settled"] for r in rows),
        )
        if before:
            report[mode]["latched_before_event"] = before
            report[mode]["preload_cutoff_ms"] = [
                round(fn(1000 * r["kill_at"] for r in rows), 4) for fn in (min, max)
            ]
    return dict(cases=len(raw), fine_cases=len(shifts), max_shift_us=round(max(shifts), 4), groups=report)
