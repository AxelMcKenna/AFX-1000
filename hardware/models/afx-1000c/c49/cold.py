"""Offline cold RUN trace, six synchronized analog channels. No hardware access."""

import argparse
import csv
import json
import math
from pathlib import Path

HEADER = "time_us,protected_mV,star5_mV,vin4_mV,reg5_mV,insert_mV,u1_out_mA".split(",")
REFERENCE = 2252.357
# Trace begins discharged, before RUN. Bounds include uncertainty.
THRESHOLDS = (4500, 4450, 4356, 4356)
NAMES = ("star", "vin4", "reg", "insert")


def inspect(records, mV, mA, ppm, trigger_us):
    if not all(math.isfinite(x) and x > 0 for x in (mV, mA, ppm, trigger_us)) or ppm >= 1e6:
        raise ValueError(
            "Supply positive finite errors for voltage, current, clock ppm and trigger alignment"
        )
    fast = 1 + ppm * 1e-6
    slow = 1 - ppm * 1e-6
    previous = None
    first_slew = reg_start = reg_input = None
    stable = [None] * 4
    flags = set()
    maxima = [0.0] * 4
    peak = power = energy = overlap = forward_charge = 0.0
    for line, row in enumerate(records, 2):
        if len(row) != len(HEADER):
            raise ValueError(f"Wrong column count on line {line}")
        t, protected, star, vin, reg, insert, current = map(float, row)
        rails = (star, vin, reg, insert)
        if not all(math.isfinite(x) for x in (t, protected, *rails, current)):
            raise ValueError(f"Non-finite sample on line {line}")
        if previous is None and t * slow + trigger_us > -1000:
            raise ValueError("Need at least 1 ms before RUN")
        if t <= trigger_us / slow and max(rails) + mV > 200:
            raise ValueError("Precharged or ambiguous RUN edge")
        if protected - mV < 4500 or protected + mV >= 5500:
            flags.add("PROTECTED outside the 4.50 to 5.50 V fixture screen")
        if min(rails) - mV < -100 or max(rails) + mV >= 5500:
            flags.add("Rail undershoot or overvoltage")
        if reg + mV > 5170:
            flags.add("REG5 above the 5.17 V charge assumption")
        if t * fast + trigger_us >= 130000:
            if reg - mV < 4927:
                flags.add("REG5 below 4.927 V by earliest arm time")
            if insert - mV < 4770:
                flags.add("INSERT5 cannot support 4.77 V at A.F1")
        if current < -mA:
            flags.add("Check U1 reverse current or current probe")
        if star > protected + 2 * mV:
            flags.add("Check prebias or source collapse across U1")
        if insert > reg + 2 * mV:
            flags.add("Check reverse drive through U15")
        upper = max(0, current + mA)
        peak = max(peak, upper)
        drop = max(0, protected - star + 2 * mV)
        if previous is not None:
            before, old_drop, old_current, old_vin = previous
            dt = (t - before) * fast
            if not 0 < dt <= 5:
                raise ValueError(f"Duplicate, reversed or >5 us sample interval on line {line}")
            # Conservative endpoint rectangles in mV, mA and us, reported in mJ.
            if t >= -trigger_us / slow and before <= 130000 / slow + trigger_us / slow:
                watts = max(drop, old_drop) * max(upper, old_current) / 1e6
                power = max(power, watts)
                energy += watts * dt / 1000
                forward_charge += max(upper, old_current) * dt / 1000
            if max(upper, old_current) >= REFERENCE:
                overlap += dt
            if first_slew is None and star + mV > 200:
                first_slew = before
            if reg_start is None and reg + mV > 200:
                reg_start = before
                reg_input = min(old_vin, vin) - mV
        for i, (value, threshold) in enumerate(zip(rails, THRESHOLDS, strict=True)):
            if value + mV < maxima[i] - 200:
                flags.add(f"{NAMES[i]} sagged by more than 200 mV during start")
            maxima[i] = max(maxima[i], value - mV)
            if value - mV < threshold:
                if stable[i] is not None:
                    flags.add(f"{NAMES[i]} fell below its screen after crossing")
                stable[i] = None
            elif stable[i] is None:
                stable[i] = t
        previous = t, drop, upper, vin
    if previous is None or previous[0] * slow - trigger_us < 135000:
        raise ValueError("Need a complete cold trace through at least 135 ms")
    if first_slew is None or reg_start is None or None in stable:
        raise ValueError("Missing rail transition or unsettled endpoint. Investigate failed start.")
    # Even at -20%, C26 alone needs this charge to reach the 4.35 V
    # operating floor from 0.20 V with no secondary supply.
    if forward_charge < 376 * (4.35 - 0.20):
        flags.add("Insufficient charge even for C26. Check probe or backfeed.")
    if reg_input < 1900:
        flags.add("Check U4 startup below the 1.90 V model point")
    if overlap:
        flags.add("U1 current reaches provisional low trip reference. Review limiting and heat.")
    deadlines = dict(zip(NAMES, (x * fast + trigger_us for x in stable), strict=True))
    if (stable[0] - first_slew) * fast > 58470:
        flags.add("STAR5 threshold interval exceeds 58.47 ms")
    if (stable[2] - stable[0]) * fast + 5 > 10000:
        flags.add("REG5 clearance trails STAR5 by over 10 ms")
    if deadlines["reg"] > 110000:
        flags.add("REG5 late at 110 ms")
    if deadlines["insert"] > 116000:
        flags.add("INSERT5 late at 116 ms")
    return dict(
        status="Engineering hold. Review raw edges and thermal limits.",
        flags=sorted(flags),
        first_reg_rise_vin4_min_mV=round(reg_input, 3),
        threshold_latest_us={k: round(x, 2) for k, x in deadlines.items()},
        before_earliest_arm_us=round(130000 - deadlines["insert"], 2),
        peak_mA=round(peak, 3),
        possible_limit_us=round(overlap, 3),
        pass_peak_W=round(power, 5),
        pass_energy_mJ=round(energy, 5),
    )


def test():
    def trace():
        for t in range(-1100, 135101, 4):

            def rise(start, duration):
                return 5000 * max(0, min(1, (t - start) / duration))

            star = rise(20000, 20000)
            yield [t, 5100, star, star, rise(28000, 2000), rise(29000, 2500), 0 if t < 20000 else 1200]

    data = list(trace())

    def run(rows):
        return inspect(rows, 5, 2, 50, 2)

    ok = run(data)
    assert not ok["flags"] and 2013 < ok["first_reg_rise_vin4_min_mV"] < 2015
    assert any("Insufficient charge" in f for f in run([r[:-1] + [0] for r in data])["flags"])
    assert 74 < ok["pass_energy_mJ"] < 75
    i = (50000 + 1100) // 4
    for index, value, reason in [
        (1, 4250, "PROTECTED"),
        (2, 3900, "star fell"),
        (3, 4300, "vin4 fell"),
        (4, 5180, "REG5 above"),
        (5, 4200, "insert fell"),
        (5, 5050, "reverse drive"),
        (6, 2251, "low trip"),
        (6, -3, "reverse current"),
    ]:
        copy = data.copy()
        copy[i] = copy[i].copy()
        copy[i][index] = value
        assert any(reason in f for f in run(copy)["flags"]), reason
    late = [[*row[:5], (row[5] if row[0] >= 116000 else 0), row[6]] for row in data]
    assert any("INSERT5 late" in f for f in run(late)["flags"])
    for index, value, reason in [(4, 4900, "below 4.927"), (5, 4600, "cannot support")]:
        copy = data.copy()
        copy[-1] = copy[-1].copy()
        copy[-1][index] = value
        assert any(reason in f for f in run(copy)["flags"])
    copy = data.copy()
    early = (30000 + 1100) // 4
    copy[early] = copy[early].copy()
    copy[early][3] = 2080
    assert any("vin4 sagged" in f for f in run(copy)["flags"])
    for bad in (
        [],
        data[100:],
        data[:-100],
        data[:i] + data[i + 1 :],
        [data[0]] + data,
        [[-1100, 5100, 300, 0, 0, 0, 0]] + data[1:],
        [["nan"] * 7],
        [[1]],
    ):
        try:
            run(bad)
        except ValueError:
            continue
        raise AssertionError("Accepted invalid trace")
    print("C49 cold capture checked with thirteen flag cases and eight invalid inputs")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--test", action="store_true")
    mode.add_argument("--trace", type=Path)
    p.add_argument("--error", type=float, nargs=4, metavar=("MV", "MA", "PPM", "TRIGGER_US"))
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        test()
    elif not a.error:
        p.error("Specify --error MV MA PPM TRIGGER_US")
    else:
        try:
            with a.trace.open(encoding="utf-8-sig", newline="") as f:
                data = csv.reader(f, strict=True)
                if next(data, None) != HEADER:
                    raise ValueError("Use " + ",".join(HEADER))
                result = inspect(data, *a.error)
        except (OSError, csv.Error, ValueError) as e:
            p.error(str(e))
        print(json.dumps(result, indent=2))
        raise SystemExit(int(bool(result["flags"])))
