"""C45 current monitor on the C44 load envelope. Use the C40 fixture unchanged."""

import csv
import itertools
import math
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c40_fault as fixture
from c17_design import write

ROOT = Path(__file__).resolve().parent / "c45"
LOW, HIGH = 118.5, 131.5
FAST, SLOW = fixture.WINDOWS["C40"][1]
RUN = 95
LOADS = (27, 28, 30, 33, 34, 36, 39)


def cases():
    for v, c, edge, trip, rc in itertools.product((4.55, 5.45), (50, 108), ("early", "late"), (0, 1), (0, 1)):
        for load in LOADS:
            yield "C45", f"remote_{load}", v, c, trip, rc, edge
            if trip == rc == 0:
                yield "disabled", f"remote_{load}", v, c, trip, rc, edge
        for mode in (
            "inrush",
            "full",
            "run_15",
            "run_18",
            "cold_15",
            "brief_15",
            "excess_cap",
            "excess_start",
        ):
            yield "C45", mode, v, c, trip, rc, edge


def light():
    # Bound downstream connector tests with almost no load before the event.
    for v, c, edge, trip, rc, ohm in itertools.product(
        (4.55, 5.45), (50, 108), ("early", "late"), (0, 1), (0, 1), (15, 18)
    ):
        yield "C45", f"idle_{ohm}", v, c, trip, rc, edge


def fine():
    for edge, trip, mode in itertools.product(
        ("early", "late"), (0, 1), ("remote_33", "remote_34", "inrush", "brief_15", "run_18")
    ):
        yield "C45", mode, 5.45, 108, trip, int(mode.startswith("remote")), edge


def deck(rev, mode, v, c, trip, rc, edge):
    parent = "disabled" if rev == "disabled" else "C40"
    s = fixture.deck(parent, mode.replace("idle_", "run_"), v, c, trip, rc, edge)
    if mode.startswith("idle_"):
        assert s.count("(1-v(trouble))*.02") == 1
        s = s.replace("(1-v(trouble))*.02", "(1-v(trouble))*.0001")
    if parent == "C40":
        before = f"Bjudge17 cmp17 0 V=u(v(avg)-{fixture.WINDOWS[parent][0][trip] / 1000})"
        assert s.count(before) == 1
        s = s.replace(before, f"Bjudge17 cmp17 0 V=u(v(avg)-{(LOW, HIGH)[trip] / 1000})")
    if mode in ("inrush", "excess_cap", "full"):
        before = ".0895*v(trouble)" if mode == "full" else "0.11503"
        assert s.count(before) == 1
        s = s.replace(before, ".0695*v(trouble)" if mode == "full" else "0.09503")
    return s.replace(parent + " + C39 ", rev + " + C44 ")


SWEEPS = [("trip.csv", cases, 20), ("fine.csv", fine, 5), ("idle.csv", light, 20)]


def verify(spice=False, save=False):
    groups = defaultdict(list)
    raw = {}
    shifts = defaultdict(list)
    for filename, sweep, step in SWEEPS:
        path = ROOT / filename
        if spice:
            with ThreadPoolExecutor(4) as workers:
                fresh = list(workers.map(lambda case: fixture.run(case, step, generate=deck), sweep()))
            if save:
                write(path, fresh)
        with path.open() as f:
            rows = list(csv.DictReader(f))
        for i, (case, row) in enumerate(zip(sweep(), rows, strict=True)):
            assert tuple(row[k] for k in fixture.KEYS) == tuple(map(str, case))
            v = {k: float(row[k]) for k in fixture.VALUES}
            assert all(map(math.isfinite, v.values()))
            if spice:
                assert all(abs(v[k] - fresh[i][k]) < 1e-6 for k in fixture.VALUES)
            rev, mode, _, _, trip, rc, edge = case
            latch = v["kill_at"] > 0
            assert (v["latched"] > 4) == latch
            assert v["peak"] < 5.5 and v["peak_ins"] < 5.25
            if latch:
                assert v["enable_max"] < 0.4 and v["commanded"] < 0.45
            else:
                assert v["latched"] < 0.1 and v["enable_max"] > 4 and v["commanded"] > 3
            if step == 5:
                assert latch == (raw[case]["kill_at"] > 0)
                for k in ("kill_at", "timer_peak"):
                    shifts[k].append(abs(raw[case][k] - v[k]) * 1e6)
                continue
            assert case not in raw
            raw[case] = v
            if mode.startswith("remote_"):
                load = int(mode.split("_")[1])
                assert 0.0004 < v["avg_start"] < 0.001 and v["armed"] > 4
                dc = 4750 / (load + 1 / 3 + 0.19 + 0.50 + 0.02)
                tau = (FAST, SLOW)[rc]
                target = 1000 if rev == "disabled" else (LOW, HIGH)[trip]
                end = dc + (v["avg_start"] * 1000 - dc) * math.exp(-150 / tau)
                assert (end > target) == latch
                if latch:
                    cross = tau * math.log((dc - v["avg_start"] * 1000) / (dc - target))
                    assert abs((v["kill_at"] - 0.51) * 1000 - cross) < 1.0
                else:
                    assert v["settled"] > 4.7
            elif mode in ("inrush", "full", "brief_15"):
                assert not latch and v["timer_peak"] < 0.003 and v["avg_peak"] < LOW / 1000
            elif mode != "excess_cap":
                assert latch
            groups[rev + "_" + mode].append(v)
    summary = {}
    for key, rows in groups.items():
        start = 0.51 if any(s in key for s in ("remote_", "run_", "idle_")) else 0
        times = [round((r["kill_at"] - start) * 1000, 4) for r in rows if r["kill_at"]]
        summary[key] = dict(
            cases=len(rows),
            latched=len(times),
            kill_ms=[min(times), max(times)] if times else [],
            max_timer_ms=round(max(r["timer_peak"] for r in rows) * 1000, 5),
            max_insert_at_740ms_V=max(r["settled"] for r in rows),
        )
    assert [summary[f"C45_remote_{r}"]["latched"] for r in LOADS] == [32, 32, 32, 32, 32, 16, 0]
    assert len(raw) == 600 and len(shifts["kill_at"]) == 20 and max(map(max, shifts.values())) < 50
    return dict(
        simulations=len(raw),
        fine_cases=len(shifts["kill_at"]),
        max_shift_us={k: round(max(v), 5) for k, v in shifts.items()},
        groups=summary,
    )
