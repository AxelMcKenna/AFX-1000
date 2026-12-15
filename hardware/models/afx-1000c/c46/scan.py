"""Find scan-band bursts in aligned C12 stereo captures. No hardware access."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import chirp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "c12"))
import bench  # noqa: E402

FS = bench.FS
SIZE = FS // 25
STEP = SIZE // 4
WINDOW = np.hanning(SIZE)
FREQ = np.fft.rfftfreq(SIZE, 1 / FS)
BAND = (FREQ >= 19100) & (FREQ <= 20100)


def scan(samples):
    report = {}
    for channel, (key, row) in enumerate(bench.measure(samples).items()):
        ref = 10 ** (row["tone_dbfs"] / 20)
        periods = []
        for second in (2, 9):
            # Leave 100 ms after the previous signal and before the next.
            start = second * FS + row["offset_frames"] + FS // 10
            block = samples[start : start + 8 * FS // 10, channel]
            frames = np.lib.stride_tricks.sliding_window_view(block, SIZE)[::STEP]
            assert len(frames) == 77
            spectrum = np.fft.rfft((frames - frames.mean(axis=1, keepdims=True)) * WINDOW)
            power = 2 * np.abs(spectrum[:, BAND]) ** 2 / (SIZE * np.sum(WINDOW**2) * ref**2)
            rms = np.sqrt(power.sum(axis=1))
            peak = int(np.argmax(rms))
            periods.append(
                dict(
                    peak_dBr=bench.db(rms[peak]),
                    average_dBr=bench.db(bench.rms(rms)),
                    peak_bin_Hz=int(FREQ[BAND][np.argmax(power[peak])]) if rms[peak] else None,
                    centre_ms=1000 * second + 120 + 10 * peak,
                )
            )
        report[key] = dict(tone_dbfs=row["tone_dbfs"], periods=periods)
    return report


def compare(reference, active):
    before, after = scan(reference), scan(active)
    flags = []
    for channel, result in after.items():
        quiet = before[channel]
        if abs(result["tone_dbfs"] - quiet["tone_dbfs"]) > 0.25:
            flags.append(f"{channel} unmatched 1 kHz gain")
        for sec, ref, test in zip((2, 9), quiet["periods"], result["periods"], strict=True):
            for field, limit in (("average_dBr", 3), ("peak_dBr", 6)):
                change = round(test[field] - ref[field], 4)
                test["change_" + field.split("_")[0] + "_dB"] = change
                if change > limit and test[field] > -140:
                    flags.append(f"{channel} {sec}s {field} rose {change} dB")
    return dict(status="HOLD for audio review", flags=flags, reference=before, active=after)


def tests():
    signal = bench.stimulus()
    signal += np.random.default_rng(46).normal(0, 1e-6, signal.shape)
    assert not compare(signal, np.pad(signal, ((83, 0), (0, 0))))["flags"]
    test = signal.copy()
    t = bench.T[: SIZE * 2]
    # One burst outside the original half-second window, the other drifting.
    at = 2 * FS + FS * 13 // 100
    test[at : at + len(t), 0] += 1.25e-5 * np.sin(2 * np.pi * 19607.843 * t)
    at = 9 * FS + FS // 2
    test[at : at + len(t), 1] += 1.25e-5 * chirp(t, 19230, t[-1], 19990)
    report = compare(signal, np.pad(test, ((123, 0), (0, 0))))
    assert {f[:4] for f in report["flags"]} == {"L 2s", "R 9s"}
    peak = report["active"]["L"]["periods"][0]
    assert abs(peak["peak_dBr"] + 80) < 0.5 and abs(peak["peak_bin_Hz"] - 19608) < 25
    assert 2130 <= peak["centre_ms"] <= 2210
    test = signal.copy()
    test[2 * FS : 3 * FS, 0] += 1e-4 * np.sin(2 * np.pi * 14000 * bench.T)
    assert not compare(signal, test)["flags"]
    assert len(compare(signal, signal * 0.9)["flags"]) == 2
    for invalid in (-signal, signal[:-1], signal[:, ::-1], signal * 10):
        try:
            scan(invalid)
        except ValueError:
            continue
        raise AssertionError("Accepted invalid capture")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--test", action="store_true")
    g.add_argument("--compare", nargs=2, metavar=("REFERENCE", "ACTIVE"))
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        tests()
        print("C46 synthetic stereo display checks passed")
    else:
        try:
            report = compare(*(bench.load(path) for path in a.compare))
        except (ValueError, OSError, EOFError) as exc:
            p.error(str(exc))
        print(json.dumps(report, indent=2))
        sys.exit(int(bool(report["flags"])))
