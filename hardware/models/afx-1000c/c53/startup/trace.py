"""Read an early RUN capture offline. A partial record never qualifies the assembly."""

import argparse
import csv
import json
import math
from itertools import pairwise
from pathlib import Path

HEADER = "time_us,star5_mV,seed_mV,reg5_mV,u1_out_mA,j4_1_mA,j4_3_mA".split(",")


def plateau_report(window, mV, mA, slow, fast):
    """Time-weighted readings over the complete plateau, retaining systematic error."""
    duration = window[-1][0] - window[0][0]

    def average(col, error):
        # A common clock scale cancels in this ratio. Use actual sample
        # intervals, with linear interpolation and no error reduction by N.
        value = math.fsum((b[0] - a[0]) * (a[col] + b[col]) / 2 for a, b in pairwise(window)) / duration
        return [round(value - error, 6), round(value + error, 6)]

    return dict(
        duration_us=[round(duration * slow, 6), round(duration * fast, 6)],
        samples=len(window),
        star_mV=average(1, mV),
        seed_mV=average(2, mV),
        u1_out_mA=average(3, mA),
        j4_1_mA=average(4, mA),
        j4_3_mA=average(5, mA),
        unallocated_mA=average(6, 3 * mA),
    )


def inspect(rows, mV, mA, ppm, trigger_us):
    if not all(math.isfinite(x) and x > 0 for x in (mV, mA, ppm, trigger_us)) or ppm >= 1e6 or mV >= 200:
        raise ValueError("Invalid uncertainty bounds")
    slow, fast = 1 - ppm * 1e-6, 1 + ppm * 1e-6
    previous = possible = certain = None
    samples = []
    flags = set()
    for line, row in enumerate(rows, 2):
        if len(row) != len(HEADER):
            raise ValueError(f"Wrong column count on line {line}")
        t, star, seed, reg, out, logic, display = map(float, row)
        if not all(math.isfinite(x) for x in (t, star, seed, reg, out, logic, display)):
            raise ValueError(f"Non-finite value on line {line}")
        if previous is None:
            if t * slow + trigger_us > -1000:
                raise ValueError("Require 1 ms before RUN")
        elif not 0 < (t - previous) * fast <= 5:
            raise ValueError(f"Missing, reversed or duplicate sample on line {line}")
        if t <= trigger_us / slow and max(star, seed, reg) + mV > 200:
            raise ValueError("Precharged rail or ambiguous RUN")
        if min(star, seed, reg) - mV < -100 or max(star, seed, reg) + mV >= 5500:
            flags.add("Voltage outside capture screen")
        if min(out, logic, display) < -mA:
            flags.add("Check reverse flow and probe polarity")
        if star + mV >= 1900 and possible is None:
            possible = previous
        if star - mV >= 1900 and certain is None:
            certain = t
        if certain is None:
            if reg + mV > 200:
                flags.add("REG5 activity before confirmed 1.90 V crossing")
        elif star - mV < 1900:
            flags.add("STAR5 may have recrossed 1.90 V")
        # Difference includes local loads, capacitors and measurement error.
        samples.append((t, star, seed, out, logic, display, out - logic - display))
        previous = t
    if not samples or previous * slow - trigger_us <= 0:
        raise ValueError("No post-RUN samples")
    lower = (possible * slow - trigger_us) if possible is not None else previous * slow - trigger_us
    upper = None if certain is None else certain * fast + trigger_us
    if lower > 110000:
        flags.add("1.90 V crossing too late for the 110 ms REG5 deadline")
    elif upper is not None and upper > 110000:
        flags.add("Crossing uncertainty overlaps or exceeds the REG5 deadline")
    plateau = None
    if upper is None:
        flags.add("No confirmed 1.90 V crossing in this capture")
        window = [a for a in samples if a[0] >= previous - 10020 / slow]
        if (window[-1][0] - window[0][0]) * slow >= 10000 and window[0][0] * slow > trigger_us:
            values = [a[1] for a in window]
            if (
                min(values) - mV > 200
                and max(values) + mV < 1900
                and max(values) - min(values) + 2 * mV <= 20
            ):
                flags.add("Possible plateau below 1.90 V over the final 10 ms")
                plateau = plateau_report(window, mV, mA, slow, fast)
    # Preserve every sample compatible with the first crossing, including its preceding sample.
    band = [
        a
        for a in samples
        if possible is not None and possible <= a[0] and (certain is None or a[0] <= certain)
    ]
    if not band:
        band = samples[-1:]

    def bounds(i, e):
        return [round(min(a[i] for a in band) - e, 6), round(max(a[i] for a in band) + e, 6)]

    return dict(
        flags=sorted(flags),
        plateau_mean=plateau,
        first_crossing_us=[lower, upper],
        band="possible crossing" if possible is not None else "final sample",
        star_mV=bounds(1, mV),
        seed_mV=bounds(2, mV),
        u1_out_mA=bounds(3, mA),
        j4_1_mA=bounds(4, mA),
        j4_3_mA=bounds(5, mA),
        unallocated_mA=bounds(6, 3 * mA),
    )


def test():
    def sample(t, ceiling=2200):
        v = min(max(t - 200, 0), ceiling)
        return [t, v, v * 0.96, 0, 900, 820, 60]

    def run(rows):
        return inspect(rows, 5, 2, 50, 2)

    rows = [sample(t) for t in range(-1100, 4001, 4)]
    q = run(rows)
    assert not q["flags"] and q["first_crossing_us"][0] < 2100 < q["first_crossing_us"][1]
    assert q["unallocated_mA"] == [14, 26]
    plateau = run(sample(t, 1760) for t in range(-1100, 111001, 4))
    assert plateau["first_crossing_us"][1] is None and len(plateau["flags"]) == 3
    assert plateau["plateau_mean"]["duration_us"][0] >= 10000
    assert plateau["plateau_mean"]["unallocated_mA"] == [14, 26]
    assert plateau["plateau_mean"]["j4_1_mA"] == [818, 822]
    # A nonuniform sample grid with a linear load change. A plain sample
    # mean would report 4 mA, while the trapezoid mean is 5 mA.
    unequal = [(t, 0, 0, 0, i, 0, 0) for t, i in [(0, 0), (1, 2), (5, 10)]]
    assert plateau_report(unequal, 1, 2, 0.99, 1.01)["j4_1_mA"] == [3, 7]
    assert q["plateau_mean"] is None
    assert run(rows[:500])["plateau_mean"] is None
    assert len(run(rows[:500])["flags"]) == 1
    assert any("recrossed" in s for s in run(rows + [sample(4004, 1500)])["flags"])
    for bad in [
        [],
        rows[:100],
        rows[:500] + rows[501:],
        rows + [rows[-1]],
        rows + [[float("nan")] * 7],
        [[-1100, 210, 0, 0, 0, 0, 0]] + rows[1:],
    ]:
        try:
            run(bad)
        except ValueError:
            continue
        raise AssertionError("Invalid trace accepted")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--trace", type=Path)
    p.add_argument("--error", type=float, nargs=4, metavar=("mV", "mA", "ppm", "trigger_us"))
    args = p.parse_args()
    if not __debug__ or bool(args.trace) != bool(args.error):
        p.error("Enable assertions and provide both --trace and --error for measurements.")
    test()
    if args.trace:
        try:
            with args.trace.open(encoding="utf-8-sig") as f:
                data = csv.reader(f)
                if next(data, None) != HEADER:
                    raise ValueError("Expected " + ",".join(HEADER))
                report = inspect(data, *args.error)
        except (OSError, ValueError, csv.Error) as e:
            p.error(str(e))
        print(json.dumps(report, indent=2))
        raise SystemExit(int(bool(report["flags"])))
    print("Synthetic early-start trace tests passed.")
