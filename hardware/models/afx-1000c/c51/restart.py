"""Offline screen of one deep RUN interruption with U14 initially released. No hardware I/O."""

import argparse
import csv
import json
import math
from pathlib import Path

HEADER = "time_us,protected_mV,on_mV,main_en_mV,deadline_mV".split(",")


def inspect(rows, mv, ppm, skew):
    if not all(math.isfinite(x) and x > 0 for x in (mv, ppm, skew)) or ppm >= 1e6:
        raise ValueError("Provide positive absolute measurement, clock and interchannel errors")
    fast = 1 + ppm * 1e-6
    slow = 1 - ppm * 1e-6
    start = last = reset = fall = off = earliest = latest = release = high_at = None
    for line, row in enumerate(rows, 2):
        if len(row) != len(HEADER):
            raise ValueError(f"Wrong column count at {line}")
        t, v, on, main, out = map(float, row)
        if not all(math.isfinite(x) for x in (t, v, on, main, out)):
            raise ValueError(f"Non-finite value at {line}")
        if (
            v - mv < 4500
            or v + mv > 5500
            or min(on, main) - mv < 0
            or out - mv < -50
            or max(on, main, out) + mv > v + 100
        ):
            raise ValueError(f"Outside stable-supply fixture limits at {line}")
        low = out + mv <= 0.24 * (v - mv)
        high = out - mv >= 0.70 * (v + mv)
        if last is None:
            if not high or min(main, on) - mv < 2500:
                raise ValueError("Start with a settled ON and released DEADLINE")
            start = last = t
            continue
        if t <= last or (t - last) * fast > 10:
            raise ValueError(f"Invalid sample spacing at {line}")
        if low and reset is None:
            reset = t
        if main - mv <= 1116 and fall is None:
            fall = last
            if reset is None or (fall - reset) * slow <= skew:
                raise ValueError("No certain DEADLINE reset before possible U1 cutoff")
        if reset is not None and release is None and not low:
            if latest is None:
                raise ValueError("DEADLINE rose early or chattered")
            release = last
        if main + mv < 1076 and on + mv < 1562:
            if earliest is not None:
                raise ValueError("Multiple interruptions")
            off = t
        if off is not None:
            if earliest is None and on + mv >= 1670 * 0.985:
                earliest = last
            if latest is None and on - mv >= 1670 * 1.015 * 1.025:
                latest = t
            if latest is not None and (on - mv < 1670 * 1.015 or main - mv < 1223):
                raise ValueError("Ambiguous recovery or another dip")
        if release is not None and low:
            raise ValueError("Partial or repeated release")
        if release is not None and high and high_at is None:
            high_at = t
        if high_at is not None and not high:
            raise ValueError("DEADLINE lost after recovery")
        last = t
    if None in (start, reset, fall, off, earliest, latest, release, high_at):
        raise ValueError("Require a full interruption and recovery")
    if min(reset - start, last - high_at) * slow < 1000:
        raise ValueError("Need 1 ms of pre- and post-event data")
    lower = (release - latest) * slow - skew
    upper = (high_at - earliest) * fast + skew
    if lower < 180000 or upper > 420010:
        raise ValueError(
            f"Cannot establish 180 to 420 ms delay including output settling, range {lower} to {upper} us"
        )
    return dict(
        reset_lead_min_us=round((fall - reset) * slow - skew, 3),
        observed_delay_us=[round(lower, 3), round(upper, 3)],
        scope="One deep interruption only. Review raw traces, pending timer and powered loads separately.",
    )


def test():
    def trace(release=320000, reset=2000):
        for t in range(0, 336000, 8):
            signal = 3000 if t < 1992 or t >= 20000 else 1500 if t < 12000 else 1000
            yield [t, 5000, signal, signal - 60, 4900 if t < reset or t >= release else 80]

    assert inspect(trace(), 10, 50, 1)["reset_lead_min_us"] > 9900
    for rows in (trace(30000), trace(reset=13000), trace(400000), [], [[0, 5000, 3000, 3000, math.nan]]):
        try:
            inspect(rows, 10, 50, 1)
        except ValueError:
            continue
        raise AssertionError("Invalid synthetic capture accepted")
    return "Synthetic traces only"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    for arg in ("mv", "ppm", "skew-us"):
        parser.add_argument("--" + arg, type=float, required=True)
    args = parser.parse_args()
    with args.capture.open() as f:
        rows = csv.reader(f)
        if next(rows, None) != HEADER:
            parser.error("Expected " + ",".join(HEADER))
        print(json.dumps(inspect(rows, args.mv, args.ppm, args.skew_us), indent=2))
