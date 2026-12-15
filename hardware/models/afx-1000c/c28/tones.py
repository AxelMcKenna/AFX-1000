"""Flag repeatable narrow lines in the two idle intervals of the C12 bench recording."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d, median_filter
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "c12"))
import bench  # noqa: E402


def scan(samples):
    result = {}
    fs = bench.FS
    window = np.hanning(fs // 2)
    for idx, (channel, row) in enumerate(bench.measure(samples).items()):
        ref = 10 ** (row["tone_dbfs"] / 20)
        readings = []
        for sec in (2, 9):
            start = sec * fs + fs // 4 + row["offset_frames"]
            block = samples[start : start + len(window), idx]
            fft = np.fft.rfft(window * (block - block.mean()))
            # Integrate a five-bin lobe and correct for window power.
            power = 2 * np.abs(fft) ** 2 / (len(block) * np.sum(window**2) * ref**2)
            db = 10 * np.log10(np.maximum(1e-20, np.convolve(power, np.ones(5), mode="same")))
            readings.append(db)
        result[channel] = np.minimum(*readings)
    return result


def compare(reference, test):
    previous = scan(reference)
    report = {}
    for key, spectrum in scan(test).items():
        baseline = maximum_filter1d(previous[key], size=7)
        floor = median_filter(spectrum, size=61)
        peaks = find_peaks(spectrum, distance=6)[0]
        matches = [
            i
            for i in peaks
            if 20 <= 2 * i <= 20000
            and spectrum[i] > -140
            and spectrum[i] - baseline[i] > 6
            and spectrum[i] - floor[i] > 12
        ]
        report[key] = dict(
            candidate_count=len(matches),
            strongest=[
                dict(
                    frequency_Hz=int(i) * 2,
                    dBr=round(float(spectrum[i]), 2),
                    change_dB=round(float(spectrum[i] - baseline[i]), 2),
                )
                for i in sorted(matches, key=lambda i: -spectrum[i])[:10]
            ],
        )
    return report


def test():
    ref = bench.stimulus()
    ref += np.random.default_rng(22).normal(0, 1e-6, ref.shape)
    unit = ref.copy()
    for offset in (2, 9):
        unit[offset * bench.FS : (offset + 1) * bench.FS, 1] += 1.25e-5 * np.sin(2 * np.pi * 703.2 * bench.T)
    unit[2 * bench.FS : 3 * bench.FS, 0] += 1e-4 * np.sin(2 * np.pi * 1180 * bench.T)
    result = compare(ref, np.pad(unit, ((93, 0), (0, 0))))
    assert result["L"]["candidate_count"] == 0
    peak = result["R"]["strongest"][0]
    assert abs(peak["frequency_Hz"] - 703.2) < 2 and abs(peak["dBr"] + 80) < 0.25
    assert all(x["candidate_count"] == 0 for x in compare(unit, unit).values())
    print("Detected repeated off-bin tone. Rejected one-time and unchanged lines.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--test", action="store_true")
    g.add_argument("--compare", nargs=2, metavar=("REFERENCE", "TEST"))
    args = p.parse_args()
    if args.test:
        test()
    else:
        print(json.dumps(compare(*(bench.load(path) for path in args.compare)), indent=2))
