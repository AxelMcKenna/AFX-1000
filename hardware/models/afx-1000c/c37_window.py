"""C37C and C37D end-to-end trip screen. Retain all C37 broad tolerance controls."""

import csv
import itertools
import math
from concurrent.futures import ThreadPoolExecutor

import c29_fault
import c37_fault
from c17_design import write

PATH = c37_fault.ROOT / "window.csv"


def cases(revised=False):
    for source, ohms, loop in [
        (5026, 22, 320),
        (5026, 22, 500),
        (4900, 22, 500),
        (4800, 22, 500),
        (5026, 23, 500),
        (5026, 24, 500),
    ] + ([(4800, 24, 500), (4800, 25, 500), (5026, 26, 500), (4800, 27, 500)] if revised else []):
        for v, c, edge, cross in itertools.product(
            (4.55, 5.45), (50, 108), ("early", "late"), (False, True)
        ):
            mode = f"cross_{ohms}" if cross else f"remote_{ohms}"
            low_tau, high_tau = (24.67, 37.16) if revised else (14.18, 21.93)
            args = ("C37D" if revised else "C37C", mode, v, c, 0.420, edge)
            if not cross:
                yield (
                    dict(
                        source_mV=source,
                        load_ohm=ohms,
                        loop_mOhm=loop,
                        trip_mA=1000,
                        tau_ms=high_tau if edge == "late" else low_tau,
                    ),
                    ("open_monitor", *args[1:]),
                )
            high = (edge == "late") != cross
            yield (
                dict(
                    source_mV=source,
                    load_ohm=ohms,
                    loop_mOhm=loop,
                    trip_mA=(188 if high else 172) if revised else (210 if high else 196.8),
                    tau_ms=high_tau if high else low_tau,
                ),
                args,
            )


def simulate(case, revised=False):
    params, args = case

    def deck(*inputs):
        rev, mode, *rest = inputs
        parent = "open_monitor" if rev == "open_monitor" else "C37"
        s = c37_fault.deck(parent, mode.split("_")[0] + "_22", *rest, revised=revised)
        for start, end in [
            ("5.026+0*v(trouble)", f"{params['source_mV'] / 1000}+0*v(trouble)"),
            ("/22.32)", f"/{params['load_ohm'] + params['loop_mOhm'] / 1000})"),
        ]:
            assert s.count(start) == 1
            s = s.replace(start, end)
        if revised:
            # Check persistence after the 150 ms stimulus. Keep the original 90 ms
            # time-to-KILL bound separately for all six comparison rows.
            assert s.count("MAX v(en) FROM=.60 TO=0.74") == 1
            s = s.replace("MAX v(en) FROM=.60 TO=0.74", "MAX v(en) FROM=.67 TO=0.74")
        # Disable monitor only. Preserve source, load, timer, UV and current limit.
        if inputs[0] == "open_monitor":
            assert "v(avg)-1.0" in s
            return s
        if revised:
            assert f"v(avg)-{params['trip_mA'] / 1000}" in s
            return s
        if params["trip_mA"] == 210:
            assert s.count("v(avg)-0.224") == 1
            return s.replace("v(avg)-0.224", "v(avg)-0.21")
        assert "v(avg)-0.1968" in s
        return s

    return params | c29_fault.run(args, deck)


def check(spice=False, save=False, *, revised=False):
    path = PATH.with_name("c37d-window.csv") if revised else PATH
    if spice:
        with ThreadPoolExecutor(4) as pool:
            live = list(pool.map(lambda case: simulate(case, revised), cases(revised)))
        if save:
            write(path, live)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == (240 if revised else 144)
    controls = 0
    delay = {}
    for i, (r, (params, args)) in enumerate(zip(rows, cases(revised), strict=True)):
        assert all(r[k] == str(v) for k, v in params.items())
        assert tuple(r[k] for k in c29_fault.FIELDS) == tuple(map(str, args))
        v = {k: float(r[k]) for k in c29_fault.VALUES}
        assert all(math.isfinite(x) for x in v.values())
        if spice:
            assert all(abs(v[k] - live[i][k]) < 1e-6 for k in v)
        assert v["armed"] > 4 and 4.75 < v["steady"] <= v["peak"] < 5.5
        assert v["branch_max"] <= (0.362001 if args[-1] == "early" else 0.456001)
        disabled = args[0] == "open_monitor"
        required = params["source_mV"] >= 4900 and params["load_ohm"] == 22
        key = f"{params['source_mV']}mV_{params['load_ohm']}R_{params['loop_mOhm']}mR"
        times = delay.setdefault(key, [])
        if revised:
            # DC asymptote includes the source, the switch, and the load loop.
            # Cases here are chosen sufficiently far from the 150 ms boundary.
            current_mA = params["source_mV"] / (
                1 / 3 + 0.190 + params["loop_mOhm"] / 1000 + params["load_ohm"]
            )
            required = current_mA > params["trip_mA"]
        else:
            required = required or params["trip_mA"] == 196.8
        if disabled or not required:
            controls += int(disabled)
            assert v["latched"] < 0.1 and v["kill_at"] == 0 and v["final_insert"] > 4.7
            assert v["commanded"] > 3 and v["enable_max"] > 4
        else:
            assert v["latched"] > 4 and v["enable_max"] < 0.4 and v["commanded"] < 0.45
            assert v["final_insert"] < 0.1 and 0.51 < v["kill_at"] < (
                0.66 if revised and i >= 144 else 0.60
            )
            times.append(round(1000 * (v["kill_at"] - 0.51), 4))
    expected = [16] * 7 + [8, 8, 0] if revised else [16, 16, 16, 8, 8, 8]
    assert controls == (80 if revised else 48) and [len(t) for t in delay.values()] == expected
    current = 4.75 / 22.5
    limit, tau = (188, 37.16) if revised else (210, 21.93)
    crossing = -tau * math.log1p(-limit / 1000 / current)
    assert (82 < crossing < 83) if revised else (115 < crossing < 116)
    return dict(
        trip_mA=[172, 188] if revised else [196.8, 210],
        control_no_shutdown=controls,
        loaded_4750mV_crossing_ms=round(crossing, 4),
        margin_mA=round(1000 * current - limit, 4),
        cases={
            k: dict(turned_off=len(t), tested=16, kill_ms=[min(t), max(t)] if t else [])
            for k, t in delay.items()
        },
    )


if __name__ == "__main__":
    print(check(True, True))
