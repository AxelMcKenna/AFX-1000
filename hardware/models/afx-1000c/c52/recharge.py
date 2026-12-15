"""C52 offline normal-run current and comparator trace checks. No hardware control."""

import argparse
import csv
import json
import math
from pathlib import Path

HEADER = "time_us,r39_mA,u15_mA,local_mV,avg_mV,trip_mV".split(",")
FAST, SLOW = 32350, 40760
LIMIT = 97.0


def review(records, ma, mv, ppm):
    if not all(math.isfinite(x) and x > 0 for x in (ma, mv, ppm)) or ppm >= 1e6:
        raise ValueError("Use positive finite absolute error bounds")
    slow = 1 - ppm / 1e6
    fast = 1 + ppm / 1e6
    prior = stable = None
    state = peak = continuous = longest = 0.0
    margin = math.inf
    for n, row in enumerate(records, 2):
        if len(row) != 6:
            raise ValueError(f"Expected six columns at line {n}")
        t, shunt, switch, rail, avg, trip = map(float, row)
        if not all(math.isfinite(x) for x in (t, shunt, switch, rail, avg, trip)):
            raise ValueError(f"Non-finite sample at line {n}")
        if min(shunt, switch) < -ma or switch + ma > 305 or rail + mv > 5250 or rail - mv < -100:
            raise ValueError(f"Outside current or rail limits at line {n}")
        # Include divider and reference tolerance for the fitted C52 ratio.
        if trip - mv < 810 or trip + mv > 840 or avg - mv < -50:
            raise ValueError(f"Check reference, divider or polarity at line {n}")
        margin = min(margin, trip - avg - 2 * mv - 12)
        if margin <= 0:
            raise ValueError(f"Insufficient measured comparator margin at line {n}")
        if prior is None:
            if rail + mv > 200 or max(shunt, switch) + ma > 5 or avg + mv > 40:
                raise ValueError("Start from a discharged board and a settled reference")
            first = t
            state = peak = 6.0
        else:
            dt = t - prior[0]
            if dt <= 0 or dt * fast > 5:
                raise ValueError(f"Timestamp or gap at line {n}")
            upper = max(shunt, prior[1]) + ma
            # Scalar comparison. Use fastest rise and slowest decay, with clock uncertainty.
            step = dt * fast / FAST if upper > state else dt * slow / SLOW
            state += (upper - state) * (-math.expm1(-step))
            peak = max(peak, state)
            if peak >= LIMIT:
                raise ValueError(f"Filtered current could reach trip at line {n}")
            continuous = continuous + dt * fast if max(switch, prior[2]) + ma >= 230 else 0.0
            longest = max(continuous, longest)
            if longest >= 3000:
                raise ValueError(f"Possible 3 ms current limit at line {n}")
        if rail - mv < 4750 or max(shunt, switch) + ma > 95.03:
            stable = None
        elif stable is None:
            stable = t
        prior = t, shunt, switch
    if stable is None or (t - stable) * slow < 5 * SLOW or (t - first) * slow < 5 * SLOW:
        raise ValueError("Need five slow time constants of settled operation after recovery")
    return dict(
        peak_filtered_mA=round(peak, 5),
        min_comparator_margin_mV=round(margin, 4),
        max_limit_us=round(longest, 4),
        status="Trace screen only. Verify charge, probe loading, missed pulses and thermal limits separately.",
    )


def test():
    def trace(events=(2000, 102000), loads=86, span=1800, monitor=705):
        for t in range(0, 315000, 4):
            pulse = any(start <= t < start + span for start in events)
            current = 0 if t < 2000 else 250 if pulse else loads
            yield [t, current, current, 0 if t < 2000 else 4900, 0 if t < 2000 else monitor, 824]

    ok = review(trace(), 1, 2, 50)
    full = review(trace((), 94), 1, 2, 50)
    assert 0 < ok["peak_filtered_mA"] < LIMIT and 94 < full["peak_filtered_mA"] < 95
    for rows, reason in [
        (trace((2000, 102000, 106000)), "Filtered"),
        (trace(monitor=810), "comparator"),
        (trace(span=3000), "3 ms"),
        (trace(loads=100), "Filtered"),
        ([], "settled"),
        ([[0, 0, 0, 0, 0, 824], [6, 0, 0, 0, 0, 824]], "gap"),
        ([[0, 0, 0, 0, 0, 1000]], "divider"),
        ([[0, 0, 0, 0, math.nan, 824]], "Non-finite"),
    ]:
        try:
            review(rows, 1, 2, 50)
        except ValueError as e:
            assert reason in str(e), e
        else:
            raise AssertionError(reason)
    return dict(synthetic_only=True, rejections=8, nominal=ok, steady=full)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("trace", type=Path)
    p.add_argument("--error", type=float, nargs=3, metavar=("MA", "MV", "PPM"), required=True)
    a = p.parse_args()
    with a.trace.open(encoding="utf-8-sig", newline="") as stream:
        data = csv.reader(stream, strict=True)
        if next(data, None) != HEADER:
            p.error("Expected " + ",".join(HEADER))
        print(json.dumps(review(data, *a.error), indent=2))
