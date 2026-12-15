"""Screen G33 restart headroom from an aligned, steady-state four-channel CSV capture."""

import argparse
import csv
import math
from pathlib import Path

FIELDS = ["time_us", "seed_V", "u25_V", "u27_V", "u37_V"]
LIMIT = 3.07 * 1.015 * 1.025


def evaluate(rows, uncertainty_mV):
    err = uncertainty_mV / 1000
    if not math.isfinite(err) or err <= 0:
        raise ValueError("Supply a positive absolute uncertainty per channel")
    low = [math.inf] * 4
    high = [-math.inf] * 4
    loss = [-math.inf] * 3
    first = last = None
    for i, row in enumerate(rows, 2):
        if len(row) != 5:
            raise ValueError(f"Check column count on line {i}")
        t, *v = map(float, row)
        if not all(map(math.isfinite, [t, *v])):
            raise ValueError(f"Non-finite value on line {i}")
        if first is None:
            first = t
        elif not 0 < t - last <= 10.000001:
            raise ValueError(f"Invalid time or sample gap on line {i}")
        last = t
        for k, value in enumerate(v):
            low[k] = min(low[k], value - err)
            high[k] = max(high[k], value + err)
            if k:
                loss[k - 1] = max(loss[k - 1], v[0] - value + 2 * err)
    if first is None or last - first < 50000:
        raise ValueError("Need at least 50 ms of continuously powered samples")
    if low[0] < 3.26 or min(low[1:]) < 3.20 or max(high) > 3.60:
        raise ValueError(f"Rail outside local limits including uncertainty, extrema {low} and {high}")
    if max(loss) > 0.044:
        raise ValueError(f"Path exceeds 44 mV including uncertainty, worst drops {loss}")
    return dict(zip(FIELDS[2:], (round(1000 * (v - LIMIT), 3) for v in low[1:]), strict=True))


def test():
    def samples(change):
        for i in range(5001):
            r = [i * 10, 3.27, 3.240, 3.238, 3.239]
            if i == 2500:
                for col, value in change.items():
                    r[col] = value
            yield r

    result = evaluate(samples({}), 2)
    assert min(result.values()) > 40
    for case in [{1: 3.261}, {2: 3.22}, {3: 3.599}, {4: float("nan")}, {0: 25001}, {0: 24990}]:
        try:
            evaluate(samples(case), 2)
        except ValueError:
            continue
        raise AssertionError("Accepted failed sample")
    print("One synthetic steady capture accepted and six failures rejected.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--error-mv", type=float)
    args = parser.parse_args()
    if args.test:
        test()
    elif args.capture and args.error_mv is not None:
        with args.capture.open() as f:
            data = csv.reader(f)
            if next(data, None) != FIELDS:
                parser.error("Use the header " + ",".join(FIELDS))
            print("Sampled margin above the calculated rising limit in mV", evaluate(data, args.error_mv))
            print("HOLD for ramp, reset, transient and hardware review.")
    else:
        parser.error("Supply --capture and --error-mv")
