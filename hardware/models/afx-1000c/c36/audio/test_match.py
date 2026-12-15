"""File-level negative controls with artificial stimuli. No target image is created."""

import argparse
import tempfile
from pathlib import Path

import numpy as np
from match import MODES, VIEWS, analyze, bench, digest, evaluate, render
from scipy.io import wavfile


def reject(f, *args):
    try:
        f(*args)
    except ValueError:
        return
    raise AssertionError("Accepted an invalid test")


def run(folder, image):
    rng = np.random.default_rng(51)
    rows = "serial,mode,channel,dry_v_rms,error_v,evidence\n"
    data = {}
    for m, volts in zip(MODES, (1.2283, 0.316228), strict=True):
        for c in "LR":
            rows += f"TEST,{m},{c},{volts},0.0005,synthetic\n"
        for view in VIEWS:
            a = bench.stimulus() * volts
            if view != "dry":
                a = np.pad(a, ((160, 0), (0, 0)))
            a += rng.normal(0, 1e-6, a.shape)
            data[m, view] = a
            wavfile.write(folder / f"{m}-{view}.wav", 48000, a.astype("f"))
    meter = folder / "levels.csv"
    meter.write_text(rows)

    def assess(audit=None):
        return analyze(folder, "TEST", 0.05, image, audit)

    result = assess()
    assert result["stock_gain_within_target"] and not result["hold_reasons"] and "c07Trim" in render(result)
    fake = dict(baseline=result, candidate={"sha256": digest(image.read_bytes())})
    reject(assess, fake)
    reject(assess, dict(fake, candidate={"sha256": "wrong"}))
    reject(assess, dict(fake, baseline=dict(result, serial="wrong")))
    fake["baseline"] = dict(result, recordings_sha256={})
    final = assess(fake)
    assert not final["hold_reasons"]
    reject(render, final)
    for bad in (
        rows.replace("TEST", "X", 1),
        rows.replace(".0005", ".0", 1),
        rows.replace("0.316228", "NaN", 1),
        rows.replace("send,L", "send,R"),
        rows.rsplit("\n", 2)[0],
    ):
        meter.write_text(bad)
        reject(assess)
    meter.write_text(rows.replace("1.2283", "1.15"))
    assert any("range ratio" in t for t in assess()["hold_reasons"])
    reject(evaluate, data, 0, False)
    reject(evaluate, data, float("nan"), False)
    x = data["master", "lit"]
    reject(bench.measure, x[:, ::-1])
    reject(bench.measure, x * 10)
    reject(bench.measure, -x)
    fault = dict(data)
    noisy = x.copy()
    noisy[2 * 48000 : 3 * 48000, 0] += 1e-4 * np.sin(2 * np.pi * 700 * bench.T)
    noisy[9 * 48000 : 10 * 48000, 0] += 1e-4 * np.sin(2 * np.pi * 700 * bench.T)
    fault["master", "lit"] = noisy
    fault["send", "quiet"] = data["send", "quiet"] * 0.65
    fault["send", "lit"] = data["send", "dry"]
    bad = evaluate(fault, 0.05, False)
    for phrase in [
        "narrow tone",
        "noise_dbr rose",
        "outside ±3",
        "lighting changes",
        "lacks processing delay",
    ]:
        assert any(phrase in t for t in bad["hold_reasons"]), bad
    reject(render, bad)
    print("Synthetic file, meter, image, retest, timing, level and tone checks passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference", type=Path)
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        run(Path(d), args.reference)
