"""C42 passive output collapse and matching independent transient calculation."""

import csv
import itertools
import math
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from c37_shop import table
from c42_design import ROOT

PARAMS = "series_ohm return_ohm fall_ms capacitance_uF initial_V diode_V slope_ohm".split()
RESULTS = "peak_A charge_C overrail_V".split()


def cases():
    return itertools.product(
        (98, 460.6), (1, 10000, 20000), (0.05, 1, 10, 100, 500), (8, 12), (2.5, 2.8), (0.2, 0.5), (2, 30)
    )


def closed_form(case):
    # With the driver off and no other paths the capacitor holds v0 until
    # the rail reaches v0 - vf. From there i grows toward C * |dV/dt|.
    rs, rl, ms, uf, v0, vf, rd = case
    r = rs + 1 / (1 / rl + 1 / 1e5) + rd
    c = uf * 1e-6
    slope = 5.25 / (ms * 0.001)
    dt = (v0 - vf) / slope
    current = c * slope * (-math.expm1(-dt / (r * c)))
    return current, c * (v0 - vf - current * r), vf + current * rd


def run(case):
    rs, rl, ms, uf, v0, vf, rd = case
    t = ms * 1e-3
    deck = f"""C42 single passive output branch, rail imposed, no op amp model
Vrail rail 0 PWL(0 5.25 {t} 0)
C412 buf ac {uf}u IC={v0}
R412 ac adc {rs}
R413 adc 0 100k
Rreturn adc 0 {rl}
Bclamp buf rail I=max(0,(v(buf)-v(rail)-{vf})/{rd})
Bamps amps 0 V=max(0,(v(buf)-v(rail)-{vf})/{rd})
Bdelta delta 0 V=v(buf)-v(rail)
.options reltol=1e-7 abstol=1e-12
.tran {t / 3000} {t * 1.001} uic
.meas tran peak_A MAX v(amps)
.meas tran charge_C INTEG v(amps) FROM=0 TO={t}
.meas tran overrail_V MAX v(delta)
.end
"""
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "case.cir"
        file.write_text(deck)
        p = subprocess.run(["ngspice", "-b", file], check=True, text=True, capture_output=True)
        log = (p.stdout + p.stderr).lower()
        assert "aborted" not in log
        row = dict(zip(PARAMS, case, strict=True))
        for key in RESULTS:
            m = re.search("^" + key.lower() + r"\s*=\s*([-0-9.e+]+)", log, re.M)
            assert m, (case, log[-400:])
            row[key] = float(m[1])
        return row


def check(spice, save):
    path = ROOT / "loss.csv"
    if spice:
        with ThreadPoolExecutor(4) as pool:
            fresh = list(pool.map(run, cases()))
        if save:
            table(path, fresh, True)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    peaks = {}
    for i, (case, row) in enumerate(zip(cases(), rows, strict=True)):
        assert [row[k] for k in PARAMS] == list(map(str, case))
        for key, calc in zip(RESULTS, closed_form(case), strict=True):
            obs = float(row[key])
            assert math.isclose(obs, calc, rel_tol=0.002, abs_tol=1e-12), (case, key, obs, calc)
            if spice:
                assert math.isclose(obs, fresh[i][key], rel_tol=0.001, abs_tol=1e-12)
        key = f"{case[0]}_series_{case[1]}_return"
        peaks.setdefault(key, []).append(
            [float(row[k]) * scale for k, scale in zip(RESULTS, (1e3, 1e6, 1), strict=True)]
        )
    return {
        k: dict(
            zip(
                ["max_mA", "max_uC_to_zero", "max_overrail_V"],
                [round(max(v), 6) for v in zip(*values, strict=True)],
                strict=True,
            )
        )
        for k, values in peaks.items()
    }


def budget():
    # Same budgets as C37. Use B-grade 5 V full temperature max per
    # channel and keep the C39 U39 allowance, without credit for lower drive.
    total = 1.64 + 3.4 + 0.16 + 2 * 2.2 + 11 + 1.5 + 2 + 0.5
    assert total <= 25.5
    top = 9100 * 1.002
    lower = 9990 * 0.998
    low = (4.75 / top - 10e-6 - 2 * 15e-9 - 2e-6) / (1 / top + 1 / lower)
    top, lower = 9100 * 0.998, 9990 * 1.002
    high = (5.25 / top + 2 * 15e-9 + 2e-6) / (1 / top + 1 / lower)
    # Conservative headroom at minimum rail with correlated divider.
    near = (4.75 / top + 2 * 15e-9 + 2e-6) / (1 / top + 1 / lower)
    assert low > 2.3 and high < 2.8 and 4.75 - near > 2.2
    return dict(
        noncoil_mA=round(total, 4),
        noncoil_spare_mA=round(25.5 - total, 4),
        reference_V=[round(low, 5), round(high, 5)],
        min_positive_span_V=round(4.75 - near, 5),
    )
