"""Adverse component and delay budgets for C26. Limits requiring measurement are explicit."""

import itertools
import math

from c26_design import contract

MA = 2500  # engineering ceiling to be checked at actual line and temperature
L_UH = 2.64  # 2.2 uH plus 20%
DELAY_US = 1.0
OV_DRIVE = 0.020
RING = 0.015
CAP_UF = 50


def check(divider=None):
    parts = {p["ref"]: p for p in contract()}

    if divider:
        for i, value in enumerate(divider, 22):
            parts[f"R{i}"]["part"] = f"{value / 1000:g}k 0.1%"

    def resist(i):
        value = parts[f"R{i}"]["part"].split()[0]
        return float(value[:-1]) * {"k": 1000, "M": 1e6}[value[-1]]

    assert all(parts["C" + str(i)]["part"] == "10u 25V X5R" for i in (14, 15, 16, *range(25, 31)))
    assert (resist(22), resist(23)) == (divider or (10000, 8960))
    assert parts["U9"]["part"] == "TLV9022PWR"

    # Includes tolerance, service temperature, solder shift and ageing.
    # Allow 7 mV total for comparator error, ground and local noise.
    def endpoints(ref, tol=0.015):
        r = resist(ref)
        return r * (1 - tol), r * (1 + tol)

    ov = []
    slope = []
    for a, b, ref, error, leak in itertools.product(
        endpoints(22, 0.002),
        endpoints(23, 0.002),
        (2.5 * 0.9975, 2.5 * 1.0025),
        (-0.007, 0.007),
        (-100e-9, 100e-9),
    ):
        slope.append(1 + a / b)
        ov.append((ref + error) * (1 + a / b) + leak * a)
    assert min(ov) > 5.24 and max(ov) < 5.34
    # 20 mV overdrive before starting the 1 us all-in detection, propagation,
    # transistor discharge and cessation budget. Bound remaining L energy once.
    trigger = max(ov) + OV_DRIVE * max(slope)
    current = MA / 1000

    def bound(c, us):
        return math.hypot(trigger + current * us / c, current * math.sqrt(L_UH / c)) + RING

    def max_time(c):
        return c / current * (math.sqrt((5.50 - RING) ** 2 - L_UH * current**2 / c) - trigger)

    peak = bound(CAP_UF, DELAY_US)
    assert peak < 5.5 < bound(30, DELAY_US)
    # UV follows the upstream logic level. Verify VOH loading <20 uA.
    uv, off = [], []
    for r, g, p, a, b, supply, drop, error, lp, lm in itertools.product(
        *(endpoints(i) for i in range(24, 29)),
        (4.50, 5.50),
        (0, 0.1),
        (-0.007, 0.007),
        (-100e-9, 100e-9),
        (-100e-9, 100e-9),
    ):
        assert supply / (a + b) + abs(lm) < 20e-6
        plus = (supply / p - lp) / (1 / r + 1 / g + 1 / p)

        def minus(v):
            return (v / a - lm) / (1 / a + 1 / b) + error

        off.append(plus - minus(drop))
        uv.append((minus(supply - drop) - plus) * (1 + r / g + r / p))
    assert min(off) > 0.10 and min(uv) > 2.9 and max(uv) < 4.40, (min(off), min(uv), max(uv))
    # POR with a fully discharged capacitor and step at RUN. Factor in input
    # leakage for two Schmitt inputs, plus an allowance for board leakage.
    reset, enable = [], []
    for r, c, v, leak, k in itertools.product(
        endpoints(32), (0.08, 0.12), (4.5, 5.5), (-3e-6, 3e-6), (0.35, 0.70)
    ):
        reset.append(-r * c / 1000 * math.log1p(-k * v / (v - r * leak)))
    for r, g, c, v, leak, t in itertools.product(
        endpoints(3), endpoints(4), (0.8, 1.2), (4.5, 5.5), (-11e-6, 11e-6), (1.183, 1.223)
    ):
        z = 1 / (1 / r + 1 / g)
        enable.append(-z * c / 1000 * math.log1p(-t / (z * (v / r - leak))))
    assert max(reset) < min(enable)
    # 0.1 V maximum at 100 uA. For fast discharge use a more conservative
    # 0.55 V at 32 mA and stop at 0.74 V. Confirm dynamic response on the bench.
    # Even assuming a 5.5 V initial capacitor voltage, cutoff is sub-ms.
    pull = 220 * 1.015
    sink = 5.5 / min(endpoints(3)) + 1e-6
    assert sink < 100e-6 and 5.5 / min(endpoints(30)) + 1e-6 < 100e-6
    assert 5.5 / (220 * 0.985) < 0.032
    hold = 0.10 + pull * sink
    transient = 0.55 + pull * sink
    down = pull * 1.2 * math.log((5.5 - transient) / (0.74 - transient))
    assert down < 1000 and hold < 0.13
    raw = dict(
        ov_cases=len(ov),
        ov_trip_V=[min(ov), max(ov)],
        uv_cases=len(uv),
        uv_trip_V=[min(uv), max(uv)],
        uv_disarmed_margin_V=min(off),
        minimum_effective_uF=CAP_UF,
        assumed_stop_us=DELAY_US,
        assumed_max_A=current,
        inductance_uH=L_UH,
        trigger_with_overdrive_V=trigger,
        peak_V=peak,
        allowed_stop_us=max_time(CAP_UF),
        sensitivity_V={
            f"{c}u_{d}us": bound(c, d) for c, d in itertools.product((15, 30, 50, 60, 90), (0.5, 1, 1.5, 2))
        },
        reset_release_ms=[min(reset), max(reset)],
        main_enable_ms=[min(enable), max(enable)],
        main_disable_to_740mV_us=down,
        kill_hold_V=hold,
        discharge_resistor_uJ=0.5 * 1.2 * 5.5**2,
    )

    def trim(v):
        if isinstance(v, dict):
            return {k: trim(x) for k, x in v.items()}
        if isinstance(v, list):
            return [trim(x) for x in v]
        return round(v, 6)

    return trim(raw)


if __name__ == "__main__":
    print(check())
