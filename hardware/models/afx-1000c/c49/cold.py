"""Offline cold RUN trace, five rail channels and optional synchronized current. No hardware access."""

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
    full = mA is not None
    errors = (mV, ppm, trigger_us) + ((mA,) if full else ())
    if not all(math.isfinite(x) and x > 0 for x in errors) or ppm >= 1e6:
        raise ValueError(
            "Supply positive finite errors for all recorded channels, clock ppm and trigger alignment"
        )
    fast = 1 + ppm * 1e-6
    slow = 1 - ppm * 1e-6
    previous = None
    first_slew = reg_start = reg_input = None
    stable = [None] * 4
    # First possible crossing is bracketed by the preceding sample. Use the
    # first certain crossing for the other side of each time interval.
    possible = [None] * 3
    certain = [None] * 3
    flags = set()
    if not full:
        flags.add("Voltage-only trace. U1 current, limiting and dissipation unverified.")
    maxima = [0.0] * 4
    peak = power = energy = overlap = forward_charge = 0.0
    for line, row in enumerate(records, 2):
        if len(row) != len(HEADER) - int(not full):
            raise ValueError(f"Wrong column count on line {line}")
        t, protected, star, vin, reg, insert, *amps = map(float, row)
        rails = (star, vin, reg, insert)
        if not all(math.isfinite(x) for x in (t, protected, *rails, *amps)):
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
        if full and amps[0] < -mA:
            flags.add("Check U1 reverse current or current probe")
        if star > protected + 2 * mV:
            flags.add("Check prebias or source collapse across U1")
        if insert > reg + 2 * mV:
            flags.add("Check reverse drive through U15")
        upper = max(0, amps[0] + mA) if full else None
        if full:
            peak = max(peak, upper)
        drop = max(0, protected - star + 2 * mV)
        if previous is not None:
            before, old_drop, old_current, old_vin = previous
            dt = (t - before) * fast
            if not 0 < dt <= 5:
                raise ValueError(f"Duplicate, reversed or >5 us sample interval on line {line}")
            # Conservative endpoint rectangles in mV, mA and us, reported in mJ.
            if full and t >= -trigger_us / slow and before <= 130000 / slow + trigger_us / slow:
                watts = max(drop, old_drop) * max(upper, old_current) / 1e6
                power = max(power, watts)
                energy += watts * dt / 1000
                forward_charge += max(upper, old_current) * dt / 1000
            if full and max(upper, old_current) >= REFERENCE:
                overlap += dt
            for i, (rail, level) in enumerate(((star, 4500), (reg, 500), (reg, 4500))):
                if possible[i] is None and rail + mV >= level:
                    possible[i] = before
                if certain[i] is None and rail - mV >= level:
                    certain[i] = t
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
    if full and forward_charge < 376 * (4.35 - 0.20):
        flags.add("Insufficient charge even for C26. Check probe or backfeed.")
    if reg_input < 1900:
        flags.add("Check U4 startup below the 1.90 V model point")
    if overlap:
        flags.add("U1 current reaches provisional low trip reference. Review limiting and heat.")
    deadlines = dict(zip(NAMES, (x * fast + trigger_us for x in stable), strict=True))
    if (stable[0] - first_slew) * fast > 58470:
        flags.add("STAR5 threshold interval exceeds 58.47 ms")
    lag = stable[2] - possible[0]
    lag *= fast if lag >= 0 else slow
    if lag > 10000:
        flags.add("REG5 clearance trails STAR5 by over 10 ms")
    rise = None
    if None in certain:
        flags.add("REG5 never definitively crossed 4.50 V")
    else:
        shortest = max(0, possible[2] - certain[1]) * slow
        longest = (certain[2] - possible[1]) * fast
        rise = [math.floor(shortest * 100) / 100, math.ceil(longest * 100) / 100]
        if shortest < 1000 * 4000 / 5170:
            flags.add("Possible fast REG5 ramp outside the 1 ms model. Review charge current.")
    if deadlines["reg"] > 110000:
        flags.add("REG5 late at 110 ms")
    if deadlines["insert"] > 116000:
        flags.add("INSERT5 late at 116 ms")
    return dict(
        status="Engineering hold. Review raw edges and thermal limits.",
        flags=sorted(flags),
        reg5_500_to_4500_us=rise,
        reg5_lag_upper_us=math.ceil(lag * 100) / 100,
        first_reg_rise_vin4_min_mV=round(reg_input, 3),
        threshold_latest_us={k: round(x, 2) for k, x in deadlines.items()},
        before_earliest_arm_us=round(130000 - deadlines["insert"], 2),
        peak_mA=round(peak, 3) if full else None,
        possible_limit_us=round(overlap, 3) if full else None,
        pass_peak_W=round(power, 5) if full else None,
        pass_energy_mJ=round(energy, 5) if full else None,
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
    lo, hi = ok["reg5_500_to_4500_us"]
    assert 1580 < lo < 1600 < hi < 1620 and ok["reg5_lag_upper_us"] < 0
    # A STAR5 plateau inside the ±5 mV uncertainty can hide an early
    # crossing for 15 ms if both edges are timed from certain readings.
    plateau = []
    rapid = []
    for t, p, s, v, reg, insert, current in data:
        rail = min(s, 4500) if t < 53000 else s
        late_reg = min(5000, max(0, (t - 51000) * 2.5))
        plateau.append([t, p, rail, rail, late_reg, late_reg, current])
        rapid.append([t, p, s, v, min(5000, max(0, (t - 28000) * 10)), insert, current])
    early = run(plateau)
    assert early["reg5_lag_upper_us"] > 14000 and any("clearance trails" in f for f in early["flags"])
    quick = run(rapid)
    assert quick["reg5_500_to_4500_us"][1] < 420 and any("fast REG5" in f for f in quick["flags"])
    assert (
        inspect([r[:-1] for r in rapid], 5, None, 50, 2)["reg5_500_to_4500_us"]
        == quick["reg5_500_to_4500_us"]
    )
    assert any("Insufficient charge" in f for f in run([r[:-1] + [0] for r in data])["flags"])
    voltage = [r[:-1] for r in data]
    partial = inspect(voltage, 5, None, 50, 2)
    assert partial["threshold_latest_us"] == ok["threshold_latest_us"]
    assert len(partial["flags"]) == 1 and partial["flags"][0].startswith("Voltage-only")
    assert all(partial[k] is None for k in ("peak_mA", "possible_limit_us", "pass_peak_W", "pass_energy_mJ"))
    voltage[-1][-1] = 4650
    assert any("cannot support" in f for f in inspect(voltage, 5, None, 50, 2)["flags"])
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
        voltage,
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
    print(
        "C49 cold capture checked with early STAR5, fast REG5, full and voltage-only modes and nine invalid inputs"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--test", action="store_true")
    mode.add_argument("--trace", type=Path)
    errors = p.add_mutually_exclusive_group()
    errors.add_argument("--voltage-error", type=float, nargs=3, metavar=("MV", "PPM", "TRIGGER_US"))
    errors.add_argument("--error", type=float, nargs=4, metavar=("MV", "MA", "PPM", "TRIGGER_US"))
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        test()
    elif not (a.error or a.voltage_error):
        p.error("Specify --error MV MA PPM TRIGGER_US or --voltage-error MV PPM TRIGGER_US")
    else:
        try:
            with a.trace.open(encoding="utf-8-sig", newline="") as f:
                data = csv.reader(f, strict=True)
                header = HEADER if a.error else HEADER[:-1]
                if next(data, None) != header:
                    raise ValueError("Use " + ",".join(header))
                if a.error:
                    result = inspect(data, *a.error)
                else:
                    mv, ppm, trigger = a.voltage_error
                    result = inspect(data, mv, None, ppm, trigger)
        except (OSError, csv.Error, ValueError) as e:
            p.error(str(e))
        print(json.dumps(result, indent=2))
        raise SystemExit(int(bool(result["flags"])))
