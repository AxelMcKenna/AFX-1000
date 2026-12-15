"""Review one C49 normal startup or restart capture offline. No hardware control."""

import argparse
import csv
import math
from collections import deque
from pathlib import Path

FIELDS = ["time_us", "r39_mA", "u15_mA", "local_mV"]
WINDOW_US = 90000
BUDGET_UC = 336.05


def review(samples, error_mA, error_mV, ppm):
    if not all(math.isfinite(v) and v > 0 for v in (error_mA, error_mV, ppm)) or ppm >= 1e6:
        raise ValueError("Use positive, finite absolute uncertainties and clock error below unity")
    fast = 1 + ppm / 1e6
    slow = 1 - ppm / 1e6
    prior = first = stable = None
    total = peak = duration = longest = 0.0
    window = deque()
    for i, row in enumerate(samples, 2):
        if len(row) != 4:
            raise ValueError(f"Line {i} needs four columns")
        t, shunt, switch, rail = map(float, row)
        if not all(math.isfinite(v) for v in (t, shunt, switch, rail)):
            raise ValueError(f"Non-finite sample on line {i}")
        if min(shunt, switch) < -error_mA:
            raise ValueError(f"Reverse current on line {i}")
        if switch + error_mA > 305:
            raise ValueError(f"Check U15 overshoot on line {i}")
        if rail + error_mV > 5250 or rail - error_mV < -100:
            raise ValueError(f"Local rail excursion on line {i}")
        if prior is None:
            first = t
            if rail + error_mV > 200 or max(shunt, switch) + error_mA > 95.03:
                raise ValueError("Start with discharged local rail and no excess current")
        else:
            dt = (t - prior[0]) * fast
            if not 0 < dt <= 5:
                raise ValueError(f"Invalid timestamps or gap over 5 us on line {i}")
            # Upper envelope between adjacent samples. Keep the full boundary
            # interval plus one maximum interval to cover windows ending between samples.
            surplus = max(0, max(shunt, prior[1]) + error_mA - 95.03)
            charge = surplus * dt / 1000
            window.append((t, charge))
            total += charge
            while window and (t - window[0][0]) * slow > WINDOW_US + 5:
                total -= window.popleft()[1]
            peak = max(peak, total)
            if peak > BUDGET_UC:
                raise ValueError(f"90 ms charge budget exceeded by line {i}")
            at_limit = max(switch, prior[2]) + error_mA >= 230
            duration = duration + dt if at_limit else 0.0
            longest = max(longest, duration)
            if longest >= 3000:
                raise ValueError(f"Possible continuous limiting for 3 ms by line {i}")
        if rail - error_mV < 4750 or max(shunt, switch) + error_mA > 95.03:
            stable = None
        elif stable is None:
            stable = t
        prior = t, shunt, switch
    if stable is None or (t - stable) * slow < 5 * 40760 or (t - first) * slow < WINDOW_US:
        raise ValueError("Need a complete recharge followed by five long filter time constants")
    if peak <= 0 or longest <= 0:
        raise ValueError("No observed limiting event. Review slow or incomplete startup separately")
    return peak, longest


def test():
    def synthetic(pulses=(2000,), width=1800, current=250, shunt=None):
        for t in range(0, 305000, 4):
            active = any(start <= t < start + width for start in pulses)
            yield (
                t,
                (current if shunt is None else shunt) if active else 90,
                current if active else 90,
                0 if t < 2000 else 4900,
            )

    peak, limit = review(synthetic((2000, 96000)), 1, 5, 50)
    assert 281 < peak < 282 and 1804 < limit < 1805

    def reject(trace, reason):
        try:
            review(trace, 1, 5, 50)
        except ValueError as e:
            assert reason in str(e), e
        else:
            raise AssertionError(reason)

    reject(synthetic((2000, 88000)), "90 ms")
    reject(synthetic(width=3000, shunt=190), "3 ms")
    reject(synthetic(current=305), "overshoot")
    reject(synthetic(current=90), "limiting event")
    reject([], "complete")
    reject([(0, 0, 0, 0), (6, 0, 0, 0)], "gap")
    reject([(0, -2, 0, 0)], "Reverse")
    reject([(0, "nan", 0, 0)], "Non-finite")
    reject([(0, 0, 0, 5250)], "excursion")
    reject([(0, 0, 0, 5000)], "discharged")
    print("C49 restart checks passed with ten negative controls")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--trace", type=Path)
    mode.add_argument("--test", action="store_true")
    parser.add_argument("--error", nargs=3, type=float, metavar=("MA", "MV", "PPM"))
    a = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    if a.test:
        test()
    elif a.error is None:
        parser.error("Require --error MA MV PPM")
    else:
        try:
            with a.trace.open(encoding="utf-8-sig", newline="") as f:
                data = csv.reader(f, strict=True)
                if next(data, None) != FIELDS:
                    raise ValueError("Use " + ",".join(FIELDS))
                charge, limit = review(data, *a.error)
                print(f"Upper bounds {charge:.3f} uC and {limit:.2f} us. HOLD for raw waveform review.")
        except (ValueError, csv.Error, OSError) as e:
            parser.error(str(e))
