"""Analyse clock-coherent stereo PCM and F06 counters. Never issues a release."""

import argparse
import json
import math
from pathlib import Path
import numpy as np
from scipy.io import wavfile


def db(x):
    return 20 * math.log10(x) if x > 0 else None


def analyse(samples, drive):
    """A settled second of coherent 997 Hz tone. Input range is [-1, 1]."""
    if samples.shape != (48000, 2) or not np.isfinite(samples).all() or np.abs(samples).max() >= 0.9999:
        raise ValueError("Expected one unclipped stereo second at 48 kHz")
    spectrum = np.abs(np.fft.rfft(samples, axis=0)) / 24000
    if drive not in ("left", "right", "silence"):
        raise ValueError("Unknown stimulus")
    if drive == "silence":
        # RMS relative to full scale sine, unweighted, no DC.
        return dict(noise_dbfs=[db(v) for v in np.linalg.norm(spectrum[20:20001], axis=0)])
    i = int(drive == "right")
    tone = spectrum[997, i]
    if tone < 0.001 or max(spectrum[996, i], spectrum[998, i]) > tone * 1e-4:
        raise ValueError("Missing tone or noncoherent capture. Check the shared clock and stimulus.")
    harmonics = np.linalg.norm(spectrum[1994:20001:997, i])
    leak = spectrum[997, 1 - i]
    spectrum[997, i] = 0
    residual = np.linalg.norm(spectrum[20:20001, i])
    return dict(
        fundamental_dbfs=db(tone),
        thd_percent=100 * harmonics / tone,
        thdn_percent=100 * residual / tone,
        crosstalk_dbr=db(leak / tone),
    )


def timing(blocks, max_us, misses):
    if (
        not all(type(v) is int and v >= 0 for v in [blocks, max_us, misses])
        or not blocks
        or not max_us
        or misses > blocks
    ):
        raise ValueError("Invalid F06 counter snapshot")
    period = 128 * 1e6 / 48000
    return dict(
        blocks=blocks,
        max_callback_us=max_us,
        deadline_misses=misses,
        period_us=round(period, 3),
        margin_us=round(period - max_us, 3),
        within_f06_guard=max_us <= 2400 and misses == 0,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav", type=Path)
    p.add_argument("drive", choices=["left", "right", "silence"])
    p.add_argument("--counters", type=int, nargs=3, metavar=("BLOCKS", "MAX_US", "MISSES"))
    args = p.parse_args()
    fs, x = wavfile.read(args.wav)
    if fs != 48000 or len(x) < 48000:
        raise ValueError("Capture must be at least one second at 48 kHz")
    if x.dtype.kind == "i":
        x = x.astype(float) / (-np.iinfo(x.dtype).min)
    elif x.dtype.kind != "f":
        raise ValueError("Use signed PCM or floating point")
    rows = [analyse(x[j : j + 48000], args.drive) for j in range(0, len(x) - 47999, 48000)]
    result = dict(stimulus=args.drive, seconds=rows, discarded_frames=len(x) % 48000)
    if args.counters:
        result["firmware"] = timing(*args.counters)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
