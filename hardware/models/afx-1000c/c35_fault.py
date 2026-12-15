"""Bound the delayed J3 load cut. Run the C33 stimuli plus separate stress and negative controls."""

import csv
import itertools
import math
from concurrent.futures import ThreadPoolExecutor

import c29_fault
import c33_fault
from c17_design import write
from c35_design import ROOT


def bounds():
    edges = []
    for sign in (-1, 1):
        # Reference, divider, comparator & wiring incl. filter leakage,
        # gain, input offset and four-wire transfer across the mounted part.
        ref = 2.5 * (1 + sign * 0.0025) / (1 + 0.0243 * (1 - sign * 0.002) / (1 + sign * 0.015))
        trip = ((ref + sign * 0.011) / (200 * (1 - sign * 0.0035)) + sign * 50e-6) / (
            0.03965 * (1 - sign * 0.005)
        )
        edges.append(trip)
    assert 0.3015 < edges[0] < edges[1] < 0.3141
    # A 3 ms continuous 456 mA interval entered from the charging load.
    # External C38 must provide 80-120 nF, R40 100k incl 1.5% drift.
    short_tau, long_tau = 0.008 * 0.985, 0.012 * 1.015
    peak = 0.456 - (0.456 - 0.12503) * math.exp(-0.003 / short_tau)
    assert peak < edges[0]
    # Do not grant the same exemption after the unit is already loaded.
    full = 0.456 - (0.456 - 0.30003) * math.exp(-0.003 / short_tau)
    assert full > edges[1]
    remote = 4.75 / 15
    assert remote > edges[1]
    delay = -long_tau * math.log1p(-edges[1] / remote)
    # Negative control. Unscreened low or high gain can consume the margin.
    assert edges[0] * 1.005 / 1.02 < 0.30003 and edges[1] * 0.995 / 0.98 > remote
    return dict(
        trip_mA=[round(x * 1000, 4) for x in edges],
        tau_ms=[7.88, 12.18],
        from_charge_peak_mA=round(peak * 1000, 3),
        from_full_peak_mA=round(full * 1000, 3),
        at_4750mV_15ohm_crossing_ms=round(1e3 * delay, 3),
        uniform_step_456mA_from_zero_ms=round(-short_tau * math.log1p(-edges[0] / 0.456) * 1e3, 3),
        conditional_sustained_W=round(5.17 * edges[1], 5),
    )


def settings():
    for rev, *args in c33_fault.settings():
        if rev == "C33":
            yield "C35", *args
    for v, c, edge in itertools.product((4.55, 5.45), (50, 108), ("early", "late")):
        for mode in ("full", "run_16", "run_18", "remote_15", "brief_15"):
            yield "C35", mode, v, c, 0.420, edge
        yield "open_monitor", "run_15", v, c, 0.420, edge


def deck(rev, mode, v, uf, d, corner):
    alternate = mode in ("run_16", "run_18", "remote_15", "brief_15", "full")
    s = c33_fault.deck("C33", "run_15" if alternate else mode, v, uf, d, corner)
    if alternate:
        if mode == "full":
            s = s.replace(
                "v(post)*((1-v(trouble))*.02+v(trouble)/15)", "min(1,v(post)*10)*(.125+.175*v(trouble))"
            )
        if mode == "brief_15":
            s = s.replace(".55 1 .550001 0)", ".512 1 .512001 0)")
        if mode == "remote_15":
            # 5.026 V set point behind 333 mOhm, about 4.92 V REG5 at the fault. 0.32 ohm additional
            # loop beyond J3. Sustained test, unlike the 40 ms fixture.
            s = s.replace("5.17+0*v(trouble)*10-v(reg))*3", "5.026+0*v(trouble)*10-v(reg))*3")
            s = s.replace("v(trouble)/15", "v(trouble)/15.32").replace(".55 1 .550001 0)", ".66 1 .660001 0)")
            assert "5.026+" in s and ".66 1" in s
        if mode in ("run_16", "run_18"):
            s = s.replace("/15)", f"/{mode[-2:]})")
    early = corner == "early"
    limit = 0.362 if early else 0.456
    trip = 0.3015 if early else 0.3141
    tau = 0.00788 if early else 0.01218
    if rev == "open_monitor":
        trip = 1.0
    for old, new in [
        ("C33 ", "C35 "),
        ("Cbad bad 0 40p", "Cbad bad 0 60p"),
        ("/.135)", "/.190)"),
        (f"v(post)-{limit * 0.135}", f"v(post)-{limit * 0.190}"),
    ]:
        assert old in s, old
        s = s.replace(old, new)
    # Current-equivalent volts, unity scaling. 50 us amplifier lag is
    # illustrative. The decision output sinks BAD_N independently of U9.
    return s.replace(
        ".end",
        f"""
Rlag16 amps isa 1k
Clag16 isa 0 50n
R40 isa avg 100k
C38 avg 0 {tau / 1e5}
Bjudge17 cmp17 0 V=u(v(avg)-{trip})
Rlag17 cmp17 cd17 1k
Clag17 cd17 0 1n
Sdet17 bad 0 cd17 0 sink
.end""",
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
    assert len(rows) == 320
    results = {}
    healthy = shutdown = 0
    expected = {
        "run_16": 4,
        "run_18": 0,
        "brief_15": 0,
        "open_monitor": 0,
        "excess_start": 4,
        "excess_cap": 4,
    }
    stress = dict.fromkeys(expected, 0)
    times = {"run_15": [], "cold_15": [], "remote_15": []}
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
            assert v["latched"] < 0.1 and v["final_insert"] > 5
        label = mode if rev == "C35" else rev
        if label in stress:
            stress[label] += int(killed)
            if label in ("brief_15", "run_16", "run_18", "open_monitor"):
                assert v["armed"] > 4 and v["steady"] > 5 and (not killed or 0.510 < v["kill_at"] < 0.55)
        elif mode in (*c29_fault.HEALTHY, "full", "inrush"):
            assert not killed and v["recovery"] > 5
            if mode != "off_on":
                assert v["kill_at"] == 0 and v["armed"] > 4
            if mode in ("inrush", "full"):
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
                        and 0.51 < v["kill_at"] < (0.55 if mode == "run_15" else 0.66)
                    )
                    times[mode].append(1000 * (v["kill_at"] - 0.51))
            if mode in ("run_8", "run_10"):
                assert 0.51 <= v["kill_at"] < 0.523
            if mode in ("cold_8", "cold_10", "missing_short", "startup_short"):
                assert 0.13 < v["kill_at"] < 0.43
            shutdown += 1
    assert stress == expected and (healthy, shutdown) == (64, 208)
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
