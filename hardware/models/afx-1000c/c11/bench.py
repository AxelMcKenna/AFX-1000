"""Offline two-channel analyser. No sound device access. See TEST.md."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import chirp, correlate

FS = 48000
FREQ = (40, 1000, 15000)
T = np.arange(FS) / FS
MARK = 0.12 * chirp(T, 200, 1, 15000) * np.hanning(FS)


def stimulus():
    data = np.zeros((12 * FS, 2))
    for second in [1, 10]:
        data[second * FS : (second + 1) * FS] = MARK[:, None]
    for ch in range(2):
        for i, f in enumerate(FREQ):
            s = (3 + 3 * ch + i) * FS
            data[s : s + FS, ch] = (
                0.125 * np.sin(2 * np.pi * f * T) * np.minimum(1, np.minimum(T, 1 - T) * 100)
            )
    return data


def load(path):
    rate, x = wavfile.read(path)
    if rate != FS or x.ndim != 2 or x.shape[1] != 2 or x.dtype.kind not in "if":
        raise ValueError("Need signed PCM or float stereo at 48 kHz")
    return x.astype(float) / (2 ** (x.dtype.itemsize * 8 - 1) if x.dtype.kind == "i" else 1)


def db(x):
    return round(float(20 * np.log10(max(x, 1e-10))), 4)


def rms(x):
    return np.sqrt(np.mean(x * x))


def band(x):
    ft = np.fft.rfft(x)
    freq = np.fft.rfftfreq(len(x), 1 / FS)
    return np.sqrt(2 * np.sum(np.abs(ft[(freq >= 20) & (freq <= 20000)]) ** 2)) / len(x)


def measure(x):
    if len(x) < 12 * FS or not np.isfinite(x).all() or np.max(np.abs(x)) >= 0.999:
        raise ValueError("Short, invalid or clipped capture")
    out = {}
    for ch, key in enumerate(("L", "R")):
        # Require sample-locked capture, no time stretching or trimming.
        signal = x[:, ch]
        corr = correlate(signal, MARK, mode="valid", method="fft")
        offset = int(np.argmax(abs(corr[: 3 * FS]))) - FS
        end = int(np.argmax(abs(corr[9 * FS :]))) - FS
        if abs(end - offset) > 1 or abs(offset) > FS or len(x) < 11 * FS + offset:
            raise ValueError("Timing drift, dropped samples or incorrect recording start")
        for at in (FS + offset, 10 * FS + end):
            quality = corr[at] / max(rms(signal[at : at + FS]) * rms(MARK) * FS, 1e-15)
            if quality < 0.65:
                raise ValueError("Missing, distorted or inverted synchronisation marker")

        def window(second, index):
            start = int((second + 0.25) * FS) + offset
            return x[start : start + FS // 2, index]

        levels = {}
        for i, f in enumerate(FREQ):
            sec = 3 + ch * 3 + i
            y = window(sec, ch)
            theta = 2 * np.pi * f * T[: len(y)]
            a, b = np.sin(theta), np.cos(theta)
            fundamental = 2 * (a * np.mean(a * y) + b * np.mean(b * y))
            amp = rms(fundamental)
            if amp < 1e-4:
                raise ValueError("Missing tone or crossed channels")
            levels[f] = db(amp)
            if f == 1000:
                residual = db(band(y - fundamental) / amp)
                leak = db(band(window(sec, 1 - ch)) / amp)
                noise = db(band(window(2, ch)) / amp)
        out[key] = dict(
            offset_frames=offset,
            tone_dbfs=levels[1000],
            noise_dbr=noise,
            thdn_db=residual,
            crosstalk_noise_db=leak,
            bass_db=round(levels[40] - levels[1000], 4),
            treble_db=round(levels[15000] - levels[1000], 4),
        )
    return out


def compare(dry, quiet, lit):
    results = {"dry": measure(dry), "quiet": measure(quiet), "lit": measure(lit)}
    for name in ("quiet", "lit"):
        for ch, row in results[name].items():
            ref = results["dry"][ch]
            row["extra_latency_ms"] = round((row["offset_frames"] - ref["offset_frames"]) / 48, 4)
            row["gain_vs_dry_db"] = round(row["tone_dbfs"] - ref["tone_dbfs"], 4)
    return results


def test():
    s = stimulus()
    delayed = np.pad(0.8 * s, ((128, 0), (0, 0)))
    noisy = delayed + np.random.default_rng(11).normal(0, 1e-5, delayed.shape)
    m = compare(s, delayed, noisy)
    for r in m["lit"].values():
        assert abs(r["gain_vs_dry_db"] + 1.938) < 0.01 and r["extra_latency_ms"] == 2.6667
        assert -79 < r["thdn_db"] < -76
    for bad in [
        s[::-1],
        s[:, ::-1],
        s * 10,
        -s,
        np.zeros_like(s),
        np.insert(s, 6 * FS, np.zeros((12, 2)), axis=0),
    ]:
        try:
            measure(bad)
        except ValueError:
            continue
        raise AssertionError("Invalid test capture accepted")
    print("Synthetic delay, attenuation, noise and invalid-capture tests passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--generate", type=Path)
    g.add_argument("--compare", nargs=3, metavar=("DRY", "QUIET", "LIT"))
    g.add_argument("--test", action="store_true")
    a = p.parse_args()
    if a.test:
        test()
    elif a.generate:
        wavfile.write(a.generate, FS, stimulus().astype("float32"))
    else:
        print(json.dumps(compare(*(load(path) for path in a.compare)), indent=2))
