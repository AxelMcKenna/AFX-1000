"""Inspect one exported USB sink trace. Offline only, with no device I/O."""

import argparse
import csv
import math
from pathlib import Path

# Time from first rising load command in microseconds. Interior windows allow
# 500 us for load transitions. Voltage is checked continuously, including edges.
WINDOWS = (
    (-2500, -500, -20, 20),
    (500, 2500, 1580, 1620),
    (3500, 5500, 1930, 1970),
    (6500, 8500, 2080, 2120),
    (9500, 11500, 2880, 2960),
    (12500, 14500, -20, 20),
)
HEADER = ["time_us", "voltage_mV", "current_mA"]


def inspect(samples, dv, di, dt):
    if not all(math.isfinite(e) and e > 0 for e in (dv, di, dt)):
        raise ValueError("Specify finite positive absolute errors in mV, mA and microseconds")
    first = last = None
    seen = [0] * len(WINDOWS)
    low, high, peak = math.inf, -math.inf, -math.inf
    for row in samples:
        t, v, i = map(float, row)
        if not all(map(math.isfinite, (t, v, i))):
            raise ValueError("Non-finite sample")
        if first is None:
            first = t
        elif t <= last or t - last > 1.000001:
            raise ValueError(f"Non-monotonic time or sample gap at {t} us")
        last = t
        low, high, peak = min(low, v - dv), max(high, v + dv), max(peak, i + di)
        if low < 4845 or high > 5355:
            raise ValueError(f"Outside the loaded W.J1 screen at {t} us")
        if peak > 3000 or i - di < -20:
            raise ValueError(f"Check load, polarity and current error at {t} us")
        for j, (start, stop, lower, upper) in enumerate(WINDOWS):
            if start - dt <= t <= stop + dt:
                if i - di < lower or i + di > upper:
                    raise ValueError(f"Load window {j + 1} missed at {t} us")
                seen[j] += 1
    if first is None or first > WINDOWS[0][0] - dt or last < WINDOWS[-1][1] + dt or not all(seen):
        raise ValueError("Incomplete load sweep")
    return dict(low_mV=low, high_mV=high, peak_mA=peak)


def read(path, dv, di, dt):
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f, strict=True)
        if next(reader, None) != HEADER:
            raise ValueError("Expected " + ",".join(HEADER))
        return inspect(reader, dv, di, dt)


def test():
    samples = [(t, 5100, (0, 1600, 1950, 2100, 2920, 0)[t // 3000 + 1]) for t in range(-3000, 15000)]
    if inspect(samples, 10, 5, 1) != dict(low_mV=5090, high_mV=5110, peak_mA=2925):
        raise AssertionError("valid synthetic trace")
    invalid = [samples[501:], samples[:-501], samples[:3000] + samples[3001:]]
    for t, v, i in [
        (0, 4854, 1600),
        (12000, 5346, 0),
        (9800, 5100, 2881),
        (6000, 5100, 2996),
        (4100, 5100, 1929),
        (1500, 5100, 0),
        (7800, 5100, 2200),
        (12800, 5100, 30),
        (8500, 5100, math.nan),
        (11000, math.inf, 2920),
        (100, 5100, -25),
    ]:
        altered = samples.copy()
        altered[t + 3000] = (t, v, i)
        invalid.append(altered)
    for bad in invalid:
        try:
            inspect(bad, 10, 5, 1)
        except ValueError:
            continue
        raise AssertionError("Accepted invalid load trace")
    print(f"Synthetic USB sweep checked, {len(invalid)} invalid traces rejected.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--test", action="store_true")
    action.add_argument("--trace", type=Path)
    parser.add_argument("--error", type=float, nargs=3, metavar=("MV", "MA", "US"))
    args = parser.parse_args()
    if args.test:
        test()
    elif not args.error:
        parser.error("Supply --error in mV, mA and microseconds")
    else:
        try:
            print(read(args.trace, *args.error))
            print("One fixture capture within screen. Engineering hold remains.")
        except (OSError, csv.Error, ValueError) as exc:
            parser.error(str(exc))
