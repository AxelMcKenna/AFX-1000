"""Check charging and interrupted feeds in isolation. The other interlocks are not simulated."""

import argparse
import csv
import itertools
import json
import math
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import recharge as rc

PATH = Path(__file__).with_name("recharge.csv")
INPUTS = "limit_mA load_mA direct_uF loop_mOhm period_ms off_ms".split()
MEASURE = "peak_mA longest_ms initial_ms lowest_V final_V".split()


def cases():
    for limit, load, cap, loop, (period, off) in itertools.product(
        (362, 456),
        (25, 125),
        (80, 120.33, 125),
        (320, 500),
        ((10, 0.2), (10, 2), (10, 5), (30, 0.2), (30, 2), (30, 8)),
    ):
        yield limit, load, cap, loop, period, off
    # Stress cases. Leave the switch on to see violation of the minimum latch timer.
    for load, cap, loop in [(125, 220, 500), (158, 125, 500), (158, 125, 1), (200, 125, 500)]:
        yield 362, load, cap, loop, 30, 8


def deck(params, trace=False, step_us=5):
    limit, load, cap, loop, period, off = params
    # Force five outages after the normal load has settled. Keep >200 ms after the last recovery.
    pause = " ".join(
        f"{x}m 1 {x + 0.001}m 0 {x + off}m 0 {x + off + 0.001}m 1"
        for x in range(150, 150 + 5 * period, period)
    )
    log = (
        ""
        if not trace
        else """
.control
set wr_singlescale
set numdgt=12
run
wrdata trace.dat v(sensed) v(rail) v(filtered)
quit
.endc"""
    )
    return f"""C37D S2 forward-only recharge sensitivity
* 5.17V with 1/3 ohm source and 135 milliohm switch. Enable is an imposed interruption.
Vrun run 0 PWL(0 0 5m 0 5.001m 1 {pause})
Bcommand wanted 0 V=v(run)*max(0,(5.17-v(limited))/(1/3+0.135))
Bfeed 0 limited I=min({limit}m,v(wanted))
C35 limited 0 120n
* R39 and copper lumped as 55 milliohm then the additional two-wire loop.
Rpath limited post 0.055
Rwire post rail {loop}m
Cdirect rail 0 {cap}u
Bload rail 0 I={load}m*min(1,max(0,10*v(rail)))
Bsense post 0 I=30u*min(1,max(0,10*v(post)))
* Current as 1V/A, positive part only. Assumed 50us monitor lag and fastest accepted filter.
Bshunt sensed 0 V=(v(limited)-v(post))/0.055
Bclip positive 0 V=max(0,v(sensed))
Rlag positive lag 1k
Clag lag 0 50n
Ebuffer drive 0 lag 0 1
R40 drive filtered 309k
C38 filtered 0 {rc.FILTER / 309000}m
* Track each uninterrupted limit interval with a 1 V/ms accumulator. Reset in 10 ns.
Bover over 0 V=u(v(wanted)-{limit}m)
Btime 0 elapsed I=1m*v(over)
Ctime elapsed 0 1u
Rtime elapsed 0 1G
Sreset elapsed 0 0 over zero
.model zero SW(ron=0.01 roff=1e12 vt=-0.5 vh=0.01)
.options method=gear maxord=1
.tran {step_us}u 500m 0 {step_us}u
.meas tran peak_mA MAX v(filtered)
.meas tran longest_ms MAX v(elapsed)
.meas tran initial_ms MAX v(elapsed) FROM=0 TO=30m
.meas tran lowest_V MIN v(rail) FROM=150m TO=300m
.meas tran final_V FIND v(rail) AT=499m
{log}
.end
"""


def simulate(params, trace=False, step_us=5):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "case.cir"
        path.write_text(deck(params, trace, step_us))
        p = subprocess.run(
            ["ngspice", "-b", path.name], cwd=folder, text=True, capture_output=True, timeout=60
        )
        log = p.stdout + p.stderr
        if p.returncode or "aborted" in log.lower():
            raise RuntimeError(log[-1500:])
        if trace:
            with (path.parent / "trace.dat").open() as f:
                # Convert the model's 1 V/A representation to nominal U17 filter and divider readings.
                def samples():
                    for line in f:
                        t, i, v, filtered = map(float, line.split())
                        yield 1000 * t, 1000 * i, v, 8 * filtered, 2.5 * 8450 / 14640

                return rc.review(samples(), 0.1, 0.001, 50)
        row = dict(zip(INPUTS, params, strict=True))
        for key in MEASURE:
            m = re.search("^" + key.lower() + r"\s*=\s*([-0-9.eE+]+)", log, re.M | re.I)
            if not m:
                raise ValueError((key, log[-1500:]))
            row[key] = round(float(m[1]) * (1000 if key == "peak_mA" else 1), 6)
        return row


def check(spice=False, save=False):
    if spice:
        with ThreadPoolExecutor(4) as pool:
            live = list(pool.map(simulate, cases()))
        if save:
            with PATH.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=INPUTS + MEASURE, lineterminator="\n")
                writer.writeheader()
                writer.writerows(live)
    with PATH.open() as f:
        rows = list(csv.DictReader(f))
    normal = []
    for n, (r, params) in enumerate(zip(rows, cases(), strict=True)):
        assert tuple(r[k] for k in INPUTS) == tuple(map(str, params))
        v = {k: float(r[k]) for k in MEASURE}
        assert all(map(math.isfinite, v.values()))
        if spice:
            assert all(abs(v[k] - live[n][k]) < 1e-5 for k in MEASURE)
        assert 0 < v["initial_ms"] <= v["longest_ms"] and 4.75 < v["final_V"] < 5.17
        assert -0.001 <= v["lowest_V"] < v["final_V"]
        if params[1] <= 125 and params[2] <= 125:
            assert v["longest_ms"] < 3 and v["peak_mA"] < rc.BASE + rc.CAP * rc.RAIL / rc.FILTER
            normal.append(v)
        elif params[1] == 158 and params[3] == 500:
            assert 2.9 < v["longest_ms"] < 3
        else:
            assert v["longest_ms"] > 3
    assert len(normal) == 144 and len(rows) == 148
    if spice:
        # Re-run the longest normal limit interval at a finer time step.
        worst = max(range(len(normal)), key=lambda n: normal[n]["longest_ms"])
        fine = simulate(list(cases())[worst], step_us=1)
        assert abs(fine["longest_ms"] - normal[worst]["longest_ms"]) < 0.01
        assert abs(fine["peak_mA"] - normal[worst]["peak_mA"]) < 0.1
        example = simulate((362, 25, 125, 500, 30, 8), True)
        assert not example["flags"], example
    return dict(
        normal=len(normal),
        stress_over_3ms=sum(float(r["longest_ms"]) > 3 for r in rows),
        peaks={k: max(row[k] for row in normal) for k in ("peak_mA", "initial_ms", "longest_ms")},
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--save", action="store_true")
    a = p.parse_args()
    if not __debug__ or a.save and not a.spice:
        p.error("Enable assertions and use --save only with --spice")
    print(json.dumps(check(a.spice, a.save), indent=2))
