"""Re-test the C36 faults with the H1 relay load and revised monitor."""

import csv
import itertools
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c29_fault
import c36_fault
from c17_design import write

ROOT = Path(__file__).resolve().parent / "c37"


def bounds(screened=False, *, revised=False):
    edges = []
    shunts = (0.04050, 0.03970) if screened else (0.0415, 0.038)
    ratio = 3300 / 6190 if screened else 0.499
    if revised:
        shunts = (0.04090, 0.03940)
        ratio = 6190 / 8450
    for s, r in zip((-1, 1), shunts, strict=True):
        ref = 2.5 * (1 + s * 0.0025) / (1 + ratio * (1 - s * 0.002) / (1 + s * 0.002))
        edges.append(((ref + s * 0.012) / (200 * (1 - s * 0.0035)) + s * 50e-6) / r)
    short, long = 0.180 * 0.080 * 0.985, 0.180 * 0.120 * 1.015
    if revised:
        assert 0.172 < edges[0] < edges[1] < 0.188
        short, long = 0.309 * 0.080 * 0.998, 0.309 * 0.120 * 1.002
        assert 0.02467 < short < long < 0.03716
    else:
        assert 0.1968 < edges[0] < edges[1] < (0.210 if screened else 0.224)
        assert 0.01418 < short < long < 0.02193
    peak = 0.456 - (0.456 - 0.12503) * math.exp(-0.003 / short)
    assert peak < edges[0] and edges[1] < 4.75 / 20
    assert (edges[1] < 4.75 / 22.5) == (screened or revised)
    return dict(
        trip_mA=[round(x * 1000, 4) for x in edges],
        margin_mA=round(1000 * (edges[0] - 0.12503), 4),
        tau_ms=[round(x * 1000, 5) for x in (short, long)],
        from_charge_peak_mA=round(peak * 1000, 3),
        at_4750mV_20ohm_crossing_ms=round(-1000 * long * math.log1p(-edges[1] * 20 / 4.75), 3),
        conditional_sustained_W=round(5.17 * edges[1], 5),
    )


def settings():
    for rev, *args in c36_fault.settings():
        yield ("C37" if rev == "C36" else rev), *args
    for v, c, edge in itertools.product((4.55, 5.45), (50, 108), ("early", "late")):
        for mode in ("cross_20", "remote_22", "cross_22", "prior_full"):
            yield "C37", mode, v, c, 0.420, edge

    for v, c, edge in itertools.product((4.55, 5.45), (50, 108), ("early", "late")):
        for mode in ("hot_20", "cross_hot_20"):
            yield "C37", mode, v, c, 0.420, edge


def inputs(screened, revised=False):
    for rev, *args in settings():
        yield (("C37D" if revised else "C37C") if (screened or revised) and rev == "C37" else rev), *args


def deck(rev, mode, v, uf, d, corner, *, screened=False, revised=False):
    parent = {
        "hot_20": "remote_20",
        "cross_hot_20": "remote_20",
        "cross_20": "remote_20",
        "remote_22": "remote_20",
        "cross_22": "remote_20",
        "prior_full": "full",
    }.get(mode, mode)
    s = c36_fault.deck("C37" if rev in ("C37C", "C37D") else rev, parent, v, uf, d, corner)
    if mode in ("full", "cross_full"):
        assert ".125+.085" in s
        s = s.replace(".125+.085", ".025+.100")
    if mode == "prior_full":
        s = s.replace(".55 1 .550001 0)", ".66 1 .660001 0)")
        assert ".66 1" in s and ".125+.085" in s
    if mode in ("remote_22", "cross_22"):
        assert "/20.32" in s
        s = s.replace("/20.32", "/22.32")
    if mode in ("hot_20", "cross_hot_20"):
        assert "/20.32" in s
        s = s.replace("/20.32", "/20.50")
    early = (corner == "early") != mode.startswith("cross_")
    trip = 1.0 if rev == "open_monitor" else 0.1968 if early else 0.210 if screened else 0.224
    tau = 0.01418 if early else 0.02193
    resistance = 180
    if revised:
        resistance = 309
        trip = 1.0 if rev == "open_monitor" else 0.172 if early else 0.188
        tau = 0.02467 if early else 0.03716
    assert "R40 isa avg 124k" in s
    return (
        s.replace("C36 ", "C37 ").split("R40 isa avg")[0]
        + f"""R40 isa avg {resistance}k
C38 avg 0 {tau / (resistance * 1000)}
Bjudge17 cmp17 0 V=u(v(avg)-{trip})
Rlag17"""
        + s.split("Rlag17")[1]
    )


def simulate(args, *, screened=False, revised=False):
    from functools import partial

    return c29_fault.run(args, partial(deck, screened=screened, revised=revised))


def check(spice=False, save=False, *, screened=False, revised=False):
    assert not (screened and revised)
    path = ROOT / ("c37d.csv" if revised else "screened.csv" if screened else "transient.csv")
    if spice:
        with ThreadPoolExecutor(4) as pool:
            live = list(
                pool.map(
                    lambda args: simulate(args, screened=screened, revised=revised),
                    inputs(screened, revised),
                )
            )
        if save:
            write(path, live)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 416
    results = {}
    healthy = shutdown = 0
    expected = {
        "remote_22": 4,
        "cross_22": 4,
        "prior_full": 4,
        "old_full": 8,
        "brief_15": 0,
        "open_monitor": 0,
        "excess_start": 4,
        "excess_cap": 4,
    }
    if revised:
        expected.update(remote_22=8, cross_22=8, prior_full=8)
    elif screened:
        expected.update(remote_22=8, cross_22=8)
    stress = dict.fromkeys(expected, 0)
    times = {
        "run_15": [],
        "cold_15": [],
        "remote_15": [],
        "remote_18": [],
        "cross_18": [],
        "remote_20": [],
        "cross_20": [],
        "hot_20": [],
        "cross_hot_20": [],
        "run_16": [],
        "run_18": [],
    }
    peaks = []
    for i, (r, args) in enumerate(zip(rows, inputs(screened, revised), strict=True)):
        rev, mode, *_, edge = args
        assert tuple(r[k] for k in c29_fault.FIELDS) == tuple(map(str, args))
        v = {k: float(r[k]) for k in c29_fault.VALUES}
        assert all(math.isfinite(x) for x in v.values())
        if spice:
            assert all(abs(v[k] - live[i][k]) < 1e-6 for k in v)
        assert 0 < v["peak"] < 5.5 and v["branch_max"] <= (0.362001 if edge == "early" else 0.456001)
        peaks.append(v["peak"])
        killed = v["latched"] > 4
        if killed:
            assert v["enable_max"] < 0.4 and v["commanded"] < 0.45 and v["final_insert"] < 0.1
        else:
            assert v["latched"] < 0.1 and v["final_insert"] > (
                4.9 if mode in ("remote_22", "cross_22") else 5
            )
        label = mode if rev in ("C37", "C37C", "C37D") else rev
        if label in stress:
            stress[label] += int(killed)
            if label in ("brief_15", "remote_22", "cross_22", "prior_full", "old_full", "open_monitor"):
                assert (
                    v["armed"] > 4
                    and v["steady"] > (4.95 if mode in ("remote_22", "cross_22") else 5)
                    and (
                        not killed
                        or 0.510
                        < v["kill_at"]
                        < (
                            0.570
                            if (screened or revised) and mode in ("remote_22", "cross_22", "prior_full")
                            else 0.55
                        )
                    )
                )
        elif mode in (*c29_fault.HEALTHY, "full", "inrush", "cross_full", "cross_charge"):
            assert not killed and v["recovery"] > 5
            if mode != "off_on":
                assert v["kill_at"] == 0 and v["armed"] > 4
            if mode in ("inrush", "full", "cross_full", "cross_charge"):
                assert v["timer_peak"] < 0.003
            healthy += 1
        else:
            assert killed, (args, v)
            if mode in times:
                if mode == "cold_15":
                    assert 0 < v["kill_at"] < 0.420
                    times[mode].append(1000 * v["kill_at"])
                else:
                    assert (
                        v["steady"] > 4.9
                        and v["armed"] > 4
                        and 0.51 < v["kill_at"] < (0.55 if mode.startswith("run_") else 0.66)
                    )
                    times[mode].append(1000 * (v["kill_at"] - 0.51))
            if mode in ("run_8", "run_10"):
                assert 0.51 <= v["kill_at"] < 0.523
            if mode in ("cold_8", "cold_10", "missing_short", "startup_short"):
                assert 0.13 < v["kill_at"] < 0.43
            shutdown += 1
    assert stress == expected and (healthy, shutdown) == (80, 272)
    assert all(len(values) == 8 for values in times.values())
    results.update(
        conditional=bounds(screened, revised=revised),
        counts=dict(normal=healthy, trip=shutdown, stress=len(rows) - healthy - shutdown),
        max_regulator_V=max(peaks),
        stress_trips_per_8=stress,
        kill_ms={key: [round(f(v), 4) for f in (min, max)] for key, v in times.items()},
    )
    return results


if __name__ == "__main__":
    print(check(True, True, screened=True))
