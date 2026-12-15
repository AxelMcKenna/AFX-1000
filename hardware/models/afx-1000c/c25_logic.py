"""Behavioural latch transient tests with externally scheduled READY and timer events."""

import itertools
import re
import subprocess
import tempfile
from pathlib import Path

from c17_design import write
from c24_cycles import PATTERNS
from c25_design import ROOT


def settings(timing):
    return itertools.product(
        (timing["earliest_arm_ms"], timing["latest_arm_ms"]),
        (*PATTERNS, (1100, 500), (0, 500), (580, 0)),
        (0, 800),
    )


def trial(arm, pattern, offset):
    on, off = pattern
    start = 200 + offset
    # For the isolated pulse check both a normal start and a fault once armed.
    first = None
    if on:
        t = start
        while t < 2200:
            if t + on > 200 + arm:
                first = max(t, 200 + arm)
                break
            if not off:
                break
            t += on + off
    # Stop the stimulus at 2.2 s. Force READY low at 2.6 s, release at 2.8 s.
    # ARM stimulus models just the first timing cycle. The delayed node
    # is gated by EN for prompt cancellation. Observe only to 2.9 s.
    driver = "0" if not on else f"PULSE(0 5 {start}m 10n 10n {on}m {on + off if off else 5000}m)"
    deck = f"""C25 gate-level model. Illustrative gate delays, ideal supply.
Vready ready 0 PWL(0 0 .2 0 .20000001 5 2.6 5 2.60000001 0 2.8 0 2.80000001 5)
Varm elapsed 0 PULSE(0 5 {200 + arm}m 10n 10n 1.6 5)
Vinject inject 0 {driver}
Bflag warn 0 V=5-u(2.2-time)*v(inject)
Barmed armed 0 V=5*u(v(en)-2.5)*u(v(elapsed)-2.5)
* U6 function table, C=armed B=1 A=warn. U3 gates in pin order.
Bclear clr0 0 V=5-5*u(v(armed)-2.5)*u(2.5-v(warn))
Bok ok0 0 V=5-5*u(v(ready)-2.5)*u(v(trip)-2.5)
Btrip trip0 0 V=5-5*u(v(ok)-2.5)*u(v(clr)-2.5)
Bstop stop0 0 V=5-5*u(v(ok)-2.5)*u(v(ready)-2.5)
Ben en0 0 V=5*u(2.5-v(stop))
"""
    for name in ("clr", "ok", "trip", "stop", "en"):
        deck += f"R{name} {name}0 {name} 100\n"
        deck += f"C{name} {name} 0 100p\n"
    deck += """.options method=gear
.tran .2m 2.9
.meas tran enable WHEN v(en)=2.5 RISE=1
.meas tran disable WHEN v(en)=2.5 FALL=1
.meas tran peak MAX v(en) FROM=2.21 TO=2.59
.meas tran floor MIN v(en) FROM=2.21 TO=2.59
.meas tran restart FIND v(en) AT=2.85
.end
"""
    return first, deck


def simulate(timing):
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "logic.cir"
        for arm, pair, offset in settings(timing):
            first, deck = trial(arm, pair, offset)
            path.write_text(deck)
            log = subprocess.check_output(["ngspice", "-b", path], text=True, stderr=subprocess.STDOUT)
            values = {}
            for key in ("enable", "disable", "peak", "floor", "restart"):
                match = re.search(r"^" + key + r"\s*=\s*([-+0-9.eE]+)", log, re.M)
                if not match:
                    raise ValueError(log[-800:])
                values[key] = float(match[1])
            rows.append(dict(arm_ms=arm, low_ms=pair[0], high_ms=pair[1], offset_ms=offset, **values))
    return rows


def check(timing, spice=False, save=False):
    import csv

    path = ROOT / "logic.csv"
    if spice:
        live = simulate(timing)
        if save:
            write(path, live)
    with path.open() as f:
        rows = [{key: float(v) for key, v in row.items()} for row in csv.DictReader(f)]
    tripped = 0
    for i, (r, params) in enumerate(zip(rows, settings(timing), strict=True)):
        assert (r["arm_ms"], (r["low_ms"], r["high_ms"]), r["offset_ms"]) == params
        first, _ = trial(*params)
        if spice:
            assert all(abs(v - live[i][k]) < 1e-6 for k, v in r.items())
        assert abs(r["enable"] - 0.2) < 0.0001 and r["restart"] > 4.9
        assert abs(1000 * r["disable"] - (2600 if first is None else first)) < 0.1
        if first is None:
            assert r["floor"] > 4.9
        else:
            assert r["peak"] < 0.1
            tripped += 1
    assert tripped == 30
    return dict(
        cases=len(rows), latched=tripped, valid_starts=len(rows) - tripped, reenabled_after_reset=len(rows)
    )


if __name__ == "__main__":
    import c25_power
    import c25_startup

    print(check(c25_power.check(c25_startup.run())["timing"], True, True))
