"""Screen two separate, time-referenced captures of the same supply-loss test."""

import argparse
import csv
import json
import math
from pathlib import Path

CONTACTS = ["time_us", "left", "right", "gate_V"]
AUDIO = ["time_us", "left_mV", "right_mV"]


def records(path, header):
    with path.open() as stream:
        rows = csv.reader(stream)
        if next(rows, None) != header:
            raise ValueError(f"Expected {header} in {path}")
        for row in rows:
            if len(row) != len(header):
                raise ValueError(f"Malformed row in {path}")
            yield row


def finite(x):
    n = float(x)
    if not math.isfinite(n):
        raise ValueError("Non-finite sample or uncertainty")
    return n


def timed(rows, jitter):
    previous = None
    for raw, *row in rows:
        t = finite(raw)
        if previous is None:
            if t > -1000 - jitter:
                raise ValueError("Insufficient pretrigger")
        elif not 0 < t - previous <= 1.000001:
            raise ValueError("Timestamp order or sample gap")
        previous = t
        yield t, row
    if previous is None or previous < 15000 + jitter:
        raise ValueError("Insufficient post-trigger coverage")


def screen(contacts, audio, skew_us, gate_error_mV, audio_error_mV):
    skew, gate_err, audio_err = map(finite, (skew_us, gate_error_mV, audio_error_mV))
    if min(skew, gate_err, audio_err) <= 0:
        raise ValueError("Positive error bounds required")
    settled = [None, None, None]
    for t, (left, right, raw) in timed(contacts, skew):
        gate = finite(raw)
        if left not in ("wet", "dry", "open") or right not in ("wet", "dry", "open"):
            raise ValueError("Contact state must be wet, dry or open")
        if t < -skew and (left != "wet" or right != "wet" or gate - gate_err / 1000 < 2.5):
            raise ValueError("Missing stable initial wet state")
        if gate - gate_err / 1000 < -0.1 or gate + gate_err / 1000 > 3.6:
            raise ValueError("Gate excursion")
        for i, ok in enumerate((left == "dry", right == "dry", gate + gate_err / 1000 <= 0.4)):
            if not ok:
                settled[i] = None
            elif settled[i] is None:
                settled[i] = t + skew
    if any(x is None or x > 5000 for x in settled):
        raise ValueError("Late transfer, reclosure or failure to hold dry")
    peaks = [0, 0]
    for _, samples in timed(audio, skew):
        for i, sample in enumerate(samples):
            peaks[i] = max(peaks[i], abs(finite(sample)) + audio_err)
    if max(peaks) > 5:
        raise ValueError("Zero-input transient exceeds 5 mV including uncertainty")
    return dict(
        latest_stable_us=dict(zip(("left", "right", "gate"), settled)),
        absolute_peak_mV=dict(zip(("left", "right"), peaks)),
        status="Sampled screens only. HOLD for trace and fixture review.",
    )


def test():
    def contacts(edit):
        for t in range(-1010, 15011):
            yield edit.get(
                t, (t, "wet" if t < 2200 else "dry", "wet" if t < 3300 else "dry", 3 if t < 65 else 0.1)
            )

    def audio(edit):
        for t in range(-1010, 15011):
            yield edit.get(t, (t, 0, -2))

    def run(c=None, a=None):
        return screen(contacts(c or {}), audio(a or {}), 10, 5, 0.5)

    good = run({3600: (3600, "dry", "open", 0.1)})
    assert good["latest_stable_us"] == dict(left=2210, right=3611, gate=75)
    for c, a in [
        ({4990: (4990, "open", "dry", 0.1)}, {}),
        ({8200: (8200, "dry", "wet", 0.1)}, {}),
        ({13000: (13000, "dry", "dry", 0.397)}, {}),
        ({-500: (-500, "dry", "wet", 3)}, {}),
        ({0: (1, "wet", "wet", 3)}, {}),
        ({100: (100, "invalid", "wet", 0.1)}, {}),
        ({}, {500: (500, -4.51, 0)}),
        ({}, {900: (900, 0, "nan")}),
    ]:
        try:
            run(c, a)
        except ValueError:
            continue
        raise AssertionError("Accepted a failing capture")
    print("Synthetic dropout with bounce accepted, eight negative controls rejected.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--test", action="store_true")
    cli.add_argument("--contacts", type=Path)
    cli.add_argument("--audio", type=Path)
    cli.add_argument("--skew-us", type=float)
    cli.add_argument("--gate-error-mv", type=float)
    cli.add_argument("--audio-error-mv", type=float)
    args = cli.parse_args()
    if args.test:
        test()
    elif None in vars(args).values():
        cli.error("Supply both files and all three uncertainties")
    else:
        print(
            json.dumps(
                screen(
                    records(args.contacts, CONTACTS),
                    records(args.audio, AUDIO),
                    args.skew_us,
                    args.gate_error_mv,
                    args.audio_error_mv,
                ),
                indent=2,
            )
        )
