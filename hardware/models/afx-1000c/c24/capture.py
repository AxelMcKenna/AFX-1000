"""Screen two synchronised C24 scope exports from one test condition. No hardware I/O."""

import argparse
import csv
import json
import math
from pathlib import Path

FIELDS = ("time_ms", "star5_v", "fault_n_v", "boost_en_v", "raw24_v")


def read(path):
    with path.open(encoding="utf-8-sig") as stream:
        reader = csv.reader(stream)
        if tuple(next(reader, ())) != FIELDS:
            raise ValueError(f"{path}: expected {','.join(FIELDS)}")
        return [tuple(map(float, row)) for row in reader]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def measure(data, fault, volts):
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
    require(ok[0] and len(gates) == 1 and run[0] == fault, "Missing or repeated enable transition")
    gate = gates[0]
    require(t[gate - 1] - t[0] >= 5, "Provide 5 ms pretrigger")
    if fault:
        require(
            len(signals) == 2 and signals[0] < gate < signals[1],
            "Hold FAULT_N low through turn-off then release",
        )
        start = signals[0]
        require(
            t[start - 1] - t[0] >= 5 and t[-1] - t[signals[1]] >= 250,
            "Capture pre-fault and 250 ms after fault release",
        )
        require(max(flag[start : gate + 1]) + volts <= 0.180, "FAULT_N low level too high")
        return t[gate - 1] - t[start], t[gate] - t[start - 1]
    require(t[-1] - t[gate] >= 1500, "Capture at least 1.5 s after enable")
    require(
        max(raw) + volts <= 25 and min(raw) >= -0.3 + volts and abs(raw[0]) + volts <= 0.5,
        "Check RAW24 startup or overshoot",
    )
    require(all(v - volts >= 23.04 for v, s in zip(raw, t) if s >= t[-1] - 100), "RAW24 has not settled")
    require(
        len(signals) in (0, 2) and (not signals or signals[0] >= gate), "Intermittent or stuck startup fault"
    )
    if not signals:
        return 0
    start, end = signals
    require(t[-1] - t[end] >= 100, "Insufficient recovery record")
    return t[end] - t[start - 1]


def compare(normal, held, volts, ms):
    require(
        all(math.isfinite(v) and v > 0 for v in (volts, ms)), "Specify positive measurement uncertainties"
    )
    startup = measure(normal, False, volts)
    low, high = measure(held, True, volts)
    # Bound initial deglitch even when the overcurrent interval is too brief to assert FAULT.
    demand = startup + 11 + ms
    early = low - ms
    total = high + 11 + ms
    require(early >= 467.27 and total <= 905.25, "Outside the C24 fault timing window")
    require(early - demand >= 49.47, "Insufficient timing margin")
    return dict(
        startup_bound_ms=round(demand, 6),
        earliest_ms=round(early, 6),
        latest_with_deglitch_ms=round(total, 6),
        margin_ms=round(early - demand, 6),
        status="Trace screen only. Retain raw captures for engineering review.",
    )


def test():
    def samples(fault=False, trip=600, pulse=150):
        return [
            (
                i / 10,
                5.1,
                0.08 if i >= 100 and i < 100 + ((trip + 25) if fault else pulse) * 10 else 5.1,
                5.1 if (i < 100 + trip * 10 if fault else i >= 80) else 0,
                24 if fault or i > 3000 else 0,
            )
            for i in range(16001)
        ]

    regular = samples()
    held = samples(True)
    assert compare(regular, held, 0.005, 0.05)["margin_ms"] > 230
    assert compare(samples(pulse=0), held, 0.005, 0.05)["startup_bound_ms"] == 11.05

    def change(i, k, value):
        copy = regular.copy()
        copy[i] = tuple(value if j == k else x for j, x in enumerate(copy[i]))
        return copy

    for startup, cut in [
        (samples(pulse=470), samples(True, 500)),
        (regular, samples(True, 900)),
        (regular, samples(True, 450)),
        (regular, held[:6300]),
        (regular, held[:6900]),
        (regular, held[:7000] + [(t, v, f, v, r) for t, v, f, _, r in held[7000:]]),
        (regular[:-2000], held),
        (regular[:60] + regular[61:], held),
        (change(88, 1, 4.8), held),
        (change(6000, 2, 0), held),
        (change(25, 3, 2.5), held),
        (change(700, 3, 0), held),
        (change(-1, 4, 22), held),
        (change(50, 0, math.nan), held),
    ]:
        try:
            compare(startup, cut, 0.005, 0.05)
        except ValueError:
            continue
        raise AssertionError("Unexpectedly accepted invalid capture")
    print("Two valid synthetic pairs accepted. Fourteen invalid pairs rejected.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--compare", nargs=2, type=Path, metavar=("STARTUP", "HELD"))
    parser.add_argument("--volts", type=float, help="absolute voltage uncertainty per channel")
    parser.add_argument("--ms", type=float, help="duration uncertainty in milliseconds")
    args = parser.parse_args()
    if args.test:
        test()
    elif args.volts is None or args.ms is None:
        parser.error("Specify --volts and --ms")
    else:
        try:
            print(json.dumps(compare(*(read(p) for p in args.compare), args.volts, args.ms), indent=2))
        except (OSError, ValueError, csv.Error) as error:
            parser.error(str(error))
