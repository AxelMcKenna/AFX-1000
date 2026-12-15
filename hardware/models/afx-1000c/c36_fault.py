"""C36. Test the installed transfer window and independent monitor / switch extremes."""

import csv
import itertools
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c29_fault
import c35_fault
from c17_design import write

ROOT = Path(__file__).resolve().parent / "c36"


def bounds():
    edges = []
    for s, r in [(-1, 0.0415), (1, 0.038)]:
        ref = 2.5 * (1 + s * 0.0025) / (1 + 0.301 * (1 - s * 0.002) / (1 + s * 0.002))
        edges.append(((ref + s * 0.011) / (200 * (1 - s * 0.0035)) + s * 50e-6) / r)
    assert 0.2273 < edges[0] < edges[1] < 0.2574
    short, long = 0.124 * 0.080 * 0.985, 0.124 * 0.120 * 1.015
    assert 0.00977 < short < long < 0.01511
    peak, full = [0.456 - (0.456 - i) * math.exp(-0.003 / short) for i in (0.12503, 0.21003)]
    assert peak < edges[0] and full > edges[1]
    remote = 4.75 / 18
    assert edges[1] < remote < 4.75 / 15
    assert 4.75 / 19 < edges[1]
    return dict(
        trip_mA=[round(x * 1000, 4) for x in edges],
        margin_mA=round(1000 * (edges[0] - 0.21003), 4),
        tau_ms=[round(x * 1000, 5) for x in (short, long)],
        from_charge_peak_mA=round(peak * 1000, 3),
        from_full_peak_mA=round(full * 1000, 3),
        at_4750mV_18ohm_crossing_ms=round(-1000 * long * math.log1p(-edges[1] / remote), 3),
        conditional_sustained_W=round(5.17 * edges[1], 5),
    )


def settings():
    for rev, *args in c35_fault.settings():
        yield ("C36" if rev == "C35" else rev), *args
    for v, c, edge in itertools.product((4.55, 5.45), (50, 108), ("early", "late")):
        for mode in ("remote_18", "remote_20", "cross_18", "cross_charge", "cross_full", "old_full"):
            yield "C36", mode, v, c, 0.420, edge


def deck(rev, mode, v, uf, d, corner):
    parent = {
        "remote_18": "remote_15",
        "remote_20": "remote_15",
        "cross_18": "remote_15",
        "cross_charge": "inrush",
        "cross_full": "full",
        "old_full": "full",
    }.get(mode, mode)
    s = c35_fault.deck(rev, parent, v, uf, d, corner)
    if parent == "remote_15" and mode != parent:
        assert "15.32" in s
        s = s.replace("/15.32", "/20.32" if mode == "remote_20" else "/18.32")
    if parent == "full" and mode != "old_full":
        assert ".125+.175" in s
        s = s.replace(".125+.175", ".125+.085")
    # Keep the original current limit, timer and arm pair. Swap both monitor
    # edges relative to that pair in the cross tests.
    early = (corner == "early") != mode.startswith("cross_")
    threshold = 1.0 if rev == "open_monitor" else 0.2273 if early else 0.2574
    tau = 0.00977 if early else 0.01511
    assert "R40 isa avg 100k" in s and "Bjudge17 cmp17" in s
    return (
        s.replace("C35 ", "C36 ").split("R40 isa avg")[0]
        + f"""R40 isa avg 124k
C38 avg 0 {tau / 124000}
Bjudge17 cmp17 0 V=u(v(avg)-{threshold})
Rlag17"""
        + s.split("Rlag17")[1]
    )


def simulate(args):
    return c29_fault.run(args, deck)


def check(spice=False, save=False):
    path = ROOT / "transient.csv"
    if spice:
        with ThreadPoolExecutor(4) as pool:
            live = list(pool.map(simulate, settings()))
        if save:
            write(path, live)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 368
    results = {}
    healthy = shutdown = 0
    expected = {
        "remote_20": 4,
        "old_full": 8,
        "brief_15": 0,
        "open_monitor": 0,
        "excess_start": 4,
        "excess_cap": 4,
    }
    stress = dict.fromkeys(expected, 0)
    times = {
        "run_15": [],
        "cold_15": [],
        "remote_15": [],
        "remote_18": [],
        "cross_18": [],
        "run_16": [],
        "run_18": [],
    }
    peaks = []
    for i, (r, args) in enumerate(zip(rows, settings(), strict=True)):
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
            assert v["latched"] < 0.1 and v["final_insert"] > (4.9 if mode == "remote_20" else 5)
        label = mode if rev == "C36" else rev
        if label in stress:
            stress[label] += int(killed)
            if label in ("brief_15", "remote_20", "old_full", "open_monitor"):
                assert (
                    v["armed"] > 4
                    and v["steady"] > (4.95 if mode == "remote_20" else 5)
                    and (not killed or 0.510 < v["kill_at"] < 0.55)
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
    assert stress == expected and (healthy, shutdown) == (80, 240)
    assert all(len(values) == 8 for values in times.values())
    results.update(
        conditional=bounds(),
        counts=dict(normal=healthy, trip=shutdown, stress=len(rows) - healthy - shutdown),
        max_regulator_V=max(peaks),
        stress_trips_per_8=stress,
        kill_ms={key: [round(f(v), 4) for f in (min, max)] for key, v in times.items()},
    )
    return results


if __name__ == "__main__":
    print(check(True, True))
