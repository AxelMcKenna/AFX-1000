"""Check whether moving the R41/R42 threshold alone can cover a 43 ohm load in 150 ms."""

import csv
from math import exp
from pathlib import Path

from c37_transfer import corners
from c45_fault import FAST, SLOW
from c49.recharge import BUDGET_UC, WINDOW_US


def ratio(fn, target):
    # Each of the 128 transfer corners is strictly increasing in the
    # nominal lower resistor fraction. Their envelopes are increasing too.
    left, right = 0.0, 1.0
    for _ in range(48):
        mid = (left + right) / 2
        if fn(corners(1 - mid, mid)) < target:
            left = mid
        else:
            right = mid
    return right


def check():
    with (Path(__file__).parent / "c51/trip.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["mode"] == "remote_43"]
    assert len(rows) == 64 and all(float(r["kill_at"]) == 0 for r in rows)
    # Recover steady voltage on the far side of the harness and forward diode.
    load = 1 / (1 / 43 + 1 / 8016 + 1 / 2675.34)
    volts = []
    for row in rows:
        post = float(row["j3_end"])
        entry = (post / 0.50 + 0.05 / (load + 0.020)) / (1 / 0.50 + 1 / 1503 + 1 / 8000 + 1 / (load + 0.020))
        local = (entry - 0.05) * load / (load + 0.020)
        volts.append(local)
        uv = (post + float(row["protected_V"]) / 10) / 2.1
        amps = (post - entry) / 0.5 + (post - uv) / 100000
        reg = post + (0.135 + 0.055) * amps
        # Include both sensing dividers in the DC balance.
        assert abs(reg + (amps + reg / (12625.2 + 11277.4)) / 3 - 4.8) < 0.000002
    local = max(volts)
    recharge = 95.03 + BUDGET_UC / FAST / (1 - exp(-(WINDOW_US / 1000) / SLOW))
    reach = min(float(r["avg_peak"]) * 1000 for r in rows)
    lower = ratio(min, recharge)
    upper = ratio(max, reach)
    assert lower > upper
    return dict(
        load_V=round(local, 5),
        steady_mW=round(1000 * local**2 / 43, 3),
        filtered_recharge_bound_mA=round(recharge, 4),
        weakest_peak_mA=round(reach, 4),
        minimum_fraction_for_recharge=round(lower, 6),
        maximum_fraction_for_150ms=round(upper, 6),
    )
