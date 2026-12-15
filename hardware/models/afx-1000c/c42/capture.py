"""Analyse one simultaneous shutdown capture on C42. Offline only."""

import argparse
import csv
import io
import json
import math
from pathlib import Path

FIELDS = "time_us,vdd_V,ref_V,buf_l_V,buf_r_V,r412_V,r432_V".split(",")


def review(stream, error):
    if not math.isfinite(error) or not 0 < error < 0.05:
        raise ValueError("Use a positive per-channel uncertainty below 50 mV in volts")
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != FIELDS:
        raise ValueError("Expected header " + ",".join(FIELDS))
    last = None
    quiet = None
    peak = [0.0, 0.0]
    above = [-math.inf] * 2
    below = [-math.inf] * 2
    for n, row in enumerate(rows, 2):
        if len(row) != len(FIELDS):
            raise ValueError(f"Expected seven columns at row {n}")
        values = list(map(float, row))
        if not all(map(math.isfinite, values)):
            raise ValueError(f"Nonfinite sample at row {n}")
        t, v, ref, left, right, rl, rr = values
        if last is None:
            start = t
            if not (4.75 + error <= v <= 5.25 - error and 2.3 + error <= ref <= 2.8 - error):
                raise ValueError("Start with settled rail and bias")
            if (
                max(abs(left - ref), abs(right - ref)) + 2 * error > 0.10
                or max(abs(rl), abs(rr)) + error > 0.1
            ):
                raise ValueError("Start with both outputs at bias and no audio")
        elif not 0 < t - last <= 1.000001:
            raise ValueError(f"Time reversal or sample gap over 1 us at row {n}")
        last = t
        if v + error > 5.25 or v < 0 or ref + error > 2.8 or ref - error < -0.1:
            raise ValueError(f"Inspect supply or bias at row {n}")
        for i, (out, drop) in enumerate(((left, rl), (right, rr))):
            # Direct differential voltage across the installed resistor.
            peak[i] = max(peak[i], (abs(drop) + error) * 1000 / 460.6)
            above[i] = max(above[i], out - v + 2 * error)
            below[i] = max(below[i], -out + error)
        if v + error > 0.1:
            quiet = None
        elif quiet is None:
            quiet = t
    if last is None or last - start < 15000 or quiet is None or last - quiet < 1000:
        raise ValueError("Require at least 15 ms ending with 1 ms at or below 0.10 V")
    return dict(
        status="HOLD for pin current, injection, stability, relay and audio review.",
        possible_output_excursion=any(x > 0 for x in above + below),
        upper_excess_V=above,
        lower_excess_V=below,
        branch_peak_bound_mA=peak,
    )


def test():
    def trial(index=None, value=None):
        s = io.StringIO()
        w = csv.writer(s)
        w.writerow(FIELDS)
        for t in range(0, 15001):
            v = max(0.060, 5 - t / 1000)
            row = [t, v, 2.5, v / 2, v / 2, 0, 0]
            if t == 8000 and index is not None:
                row[index] = value
            w.writerow(row)
        s.seek(0)
        return review(s, 0.005)

    assert not trial()["possible_output_excursion"]
    assert trial(3, 0.5)["possible_output_excursion"] and trial(4, -0.1)["possible_output_excursion"]
    for i in (5, 6):
        peaks = trial(i, -2.6)["branch_peak_bound_mA"]
        assert 5.65 < peaks[i - 5] < 5.66 and peaks[6 - i] < 0.02
    for index, value in [(0, 8002), (0, 7999), (1, "nan"), (2, 2.85), (3, "inf"), (6, "")]:
        try:
            trial(index, value)
        except ValueError:
            continue
        raise AssertionError((index, value))
    print("C42 synthetic output capture checks passed")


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
                result = review(f, a.error)
                print(json.dumps(result, indent=2))
                if result["possible_output_excursion"]:
                    raise SystemExit(1)
        except (OSError, csv.Error, ValueError) as e:
            p.error(str(e))
