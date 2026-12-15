"""Screen three C27 scope exports from one test condition. No hardware I/O."""

import argparse
import csv
import json
import math
from pathlib import Path

FIELDS = ("time_ms", "star5_v", "fault_n_v", "boost_en_v", "raw24_v")


def read(path, startup):
    fields = FIELDS if startup else (*FIELDS[:-1], "armed_v")
    with path.open(encoding="utf-8-sig") as stream:
        reader = csv.reader(stream)
        if tuple(next(reader, ())) != fields:
            raise ValueError(f"{path}: expected {','.join(fields)}")
        return [tuple(map(float, row)) for row in reader]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def screen(data, kind, volts, ms):
    require(0 < volts < 0.1 and 0 < ms <= 0.2, "Use positive absolute uncertainty bounds")
    require(len(data) > 2, "Missing trace")
    require(all(len(r) == 5 and all(map(math.isfinite, r)) for r in data), "Invalid or missing sample")
    t, rail, flag, enable, raw = zip(*data)
    require(all(0 < b - a <= 0.100001 for a, b in zip(t, t[1:])), "Time must increase with gaps <=100 us")
    require(min(rail) - volts >= 4.50 and max(rail) + volts < 5.50, "STAR5 out of range")
    require(max(rail) - min(rail) + 2 * volts <= 0.100001, "STAR5 excursion too large")

    def digital(values):
        bits = []
        for v, supply in zip(values, rail):
            require(-0.3 + volts <= v <= supply + 0.3 - volts, "Logic overvoltage or undershoot")
            if v + volts <= 0.20 * (supply - volts):
                bits.append(False)
            elif v - volts >= 0.70 * (supply + volts):
                bits.append(True)
            else:
                raise ValueError("Indeterminate logic sample. Inspect transition and capture quality.")
        return bits

    def edges(values):
        return [i for i in range(1, len(values)) if values[i] != values[i - 1]]

    ok, run = digital(flag), digital(enable)
    gates = edges(run)
    signals = edges(ok)
    require(ok[0] and not run[0] and t[-1] - t[0] >= 1500, "Begin before enable, record >=1.5 s")
    require(len(gates) == (1 if kind == "start" else 2), "Unexpected enable edges")
    gate = gates[0]
    require(t[-1] - t[gate] - ms >= 1500, "Record at least 1.5 s after enable")
    require(t[gate - 1] - t[0] - ms >= 5 and (not signals or signals[0] >= gate), "Invalid pretrigger")

    def bounds(a, b):
        return (t[b - 1] - t[a] - ms, t[b] - t[a - 1] + ms)

    if kind == "start":
        require(
            max(raw) + volts <= 25
            and min(raw) - volts >= -0.3
            and max(abs(x) for x in raw[:gate]) + volts <= 0.5,
            "RAW24 precharge or overshoot",
        )
        require(
            all(x - volts >= 23.04 for x, stamp in zip(raw, t) if stamp >= t[-1] - 100 - ms),
            "Unsettled RAW24",
        )
        require(len(signals) in (0, 2), "Interrupted or stuck startup flag")
        latest = bounds(gate, signals[1])[1] if signals else 0
        require(latest <= 588.25, "Late startup flag")
        return dict(last_release_upper_ms=latest)

    arm = digital(raw)
    transitions = edges(arm)
    require(not arm[0] and len(transitions) == 2, "ARMED must rise once and reset")
    rise, fall = transitions
    cut = gates[1]
    require(gate < rise <= cut <= fall, "ARMED sequence")
    early, late = bounds(gate, rise)
    require(644.698158 <= early <= late <= 719.677476, "ARMED delay")
    require(
        len(signals) == 2 and signals[0] <= cut < signals[1], "Hold fixture low through shutoff and release"
    )
    start, end = signals
    require(max(flag[start:end]) + volts <= 0.18 and t[-1] - t[end] - ms >= 250, "Low level or retention")
    require(bounds(cut, fall)[1] <= 1, "Timer failed to reset promptly")
    if kind == "held":
        require(bounds(gate, start)[1] <= 20, "Assert near startup")
        trigger = rise
    else:
        require(kind == "armed" and bounds(rise, start)[0] >= 10, "Assert after arming")
        trigger = start
    upper = bounds(trigger, cut)[1]
    require(upper <= 1, "Slow shutdown")
    return dict(arm_bounds_ms=[early, late], shutdown_upper_ms=upper)


def test():
    def trace(kind, rise=680, cut_lag=0.2, release=510, retry=False):
        trigger = rise if kind == "held" else rise + 30
        cut = trigger + cut_lag
        start = 10 if kind == "held" else rise + 30
        for i in range(-100, 16001):
            t = i / 10
            if kind == "start":
                yield t, 5.1, 0 if 15 <= t < release else 5.1, 5.1 if t >= 0 else 0, 24 if t > 530 else 0
            else:
                yield (
                    t,
                    5.1,
                    0 if start <= t < cut + 10 else 5.1,
                    5.1 if 0 <= t < cut or (retry and t > 900) else 0,
                    5.1 if rise <= t < cut + 0.2 else 0,
                )

    for kind in ("start", "held", "armed"):
        screen(list(trace(kind)), kind, 0.005, 0.05)
    for kind, options in [
        ("start", dict(release=590)),
        ("held", dict(rise=640)),
        ("armed", dict(rise=720)),
        ("armed", dict(cut_lag=1.1)),
        ("held", dict(retry=True)),
    ]:
        try:
            screen(list(trace(kind, **options)), kind, 0.005, 0.05)
        except ValueError:
            continue
        raise AssertionError(options)
    print("Three synthetic recordings accepted, five violations rejected.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument("--test", action="store_true")
    action.add_argument("--recordings", nargs=3, type=Path, metavar=("START", "HELD", "ARMED"))
    p.add_argument("--ms", type=float)
    p.add_argument("--volts", type=float)
    a = p.parse_args()
    if a.test:
        test()
    else:
        if a.ms is None or a.volts is None:
            p.error("Provide --ms and --volts")
        print(
            json.dumps(
                {
                    kind: screen(read(path, kind == "start"), kind, a.volts, a.ms)
                    for path, kind in zip(a.recordings, ("start", "held", "armed"))
                },
                indent=2,
            )
        )
