"""Offline shutdown waveform screen for C41 U28. No hardware control."""

import argparse
import csv
import io
import math
from pathlib import Path

FIELDS = "time_us,vdd_V,ref_V,bias_V,pad_l_V,pad_r_V".split(",")


def review(stream, error):
    if not math.isfinite(error) or not 0 < error < 0.05:
        raise ValueError("Specify a positive absolute per-channel error below 50 mV in volts")
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != FIELDS:
        raise ValueError("Expected header " + ",".join(FIELDS))
    last = None
    peak = 0
    differential = 0
    start = None
    for n, row in enumerate(rows, 2):
        if len(row) != 6:
            raise ValueError(f"Row {n} needs six columns")
        values = list(map(float, row))
        t, v, ref, bias, left, right = values
        if not all(map(math.isfinite, values)):
            raise ValueError(f"Nonfinite sample at row {n}")
        if last is None:
            if (
                not 4.75 + error <= v <= 5.25 - error
                or not 2.3 + error <= ref <= 2.8 - error
                or abs(ref - bias) + 2 * error > 0.1
            ):
                raise ValueError("Start on a settled, healthy supply and reference")
            start = t
        elif not 0 < t - last <= 1.000001:
            raise ValueError(f"Time reversal or sample gap over 1 us at row {n}")
        last = t
        if v + error > 5.25 or ref + error > 2.8 or ref - error < -0.2 or v < 0:
            raise ValueError(f"Inspect supply or reference at row {n}")
        current = (abs(ref - bias) + 2 * error) / 460.6 * 1000
        if current > 3 / 460.6 * 1000:
            raise ValueError(f"R542 drop exceeds 3 V at row {n}")
        peak = max(peak, current)
        for x in (left, right, bias):
            if x - error < -0.5 or x - v + 2 * error > 0.5:
                raise ValueError(f"Review input clamp excursion at row {n}")
        excess = max(abs(bias - left), abs(bias - right)) - v + 3 * error
        if excess > 0.2:
            raise ValueError(f"U28 differential limit at row {n}")
        differential = max(differential, excess)
        if v + error > 0.1:
            active = t
    if last is None or last - start < 15000 or last - active < 1000:
        raise ValueError("Require at least 15 ms and a final 1 ms at or below 0.10 V")
    return f"R542 contribution <= {peak:.4f} mA, differential excess above VDD <= {differential:.4f} V. HOLD for independent pin, contact and audio evidence."


def test():
    def trial(change=None, error=0.005):
        data = io.StringIO()
        w = csv.writer(data)
        w.writerow(FIELDS)
        for t in range(15002):
            v = max(0, 5 - t / 1000)
            row = [t, v, 2.5, v / 2, v / 2, v / 2]
            if t == 7000 and change:
                row[change[0]] = change[1]
            w.writerow(row)
        data.seek(0)
        return review(data, error)

    assert "HOLD" in trial()
    for change in [
        (0, 7002),
        (1, "nan"),
        (2, 2.81),
        (3, 0.19),
        (4, -0.19),
        (5, 0.19),
        (5, "inf"),
        (2, -0.21),
        (3, 0.51),
    ]:
        try:
            trial(change)
        except ValueError:
            continue
        raise AssertionError(change)
    print("C41 synthetic input capture checks passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument("--test", action="store_true")
    action.add_argument("--capture", type=Path)
    p.add_argument("--error-V", dest="error", type=float)
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        test()
    elif a.error is None:
        p.error("Specify --error-V")
    else:
        try:
            with a.capture.open(encoding="utf-8-sig", newline="") as f:
                print(review(f, a.error))
        except (OSError, csv.Error, ValueError) as e:
            p.error(str(e))
