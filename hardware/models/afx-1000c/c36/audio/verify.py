"""Exercise the C34 passive network and the actual neutral C33 DSP on the host."""

import argparse
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from match import HERE, MODES, bench, evaluate, render

MODEL = HERE.parents[1]
NOMINAL = {"master": 0.775 * 10**0.2, "send": math.sqrt(0.1)}


def circuit():
    parts = {r["ref"]: r for r in json.loads((MODEL / "c34/audio/components.json").read_text())}

    def nets(ref):
        return [p["net"] for p in parts[ref]["pins"]]

    assert nets("K2") == ["+5V", "IP_L", "PAD_L", None, None, "PAD_R", "IP_R", "GAIN_LOW"]
    assert nets("K3") == ["+5V", None, "FB_L", "OP_L", "OP_R", "FB_R", None, "GAIN_LOW"]
    assert nets("U28") == ["BUF_L", "PAD_L", "VREF_2V5", "GND", "VREF_2V5", "PAD_R", "BUF_R", "+5V"]
    assert nets("U29") == ["LINE_L", "FB_L", "LINE_BIAS", "GND", "LINE_BIAS", "FB_R", "LINE_R", "A24"]
    expected = dict(
        C410="INPUT_AC IN",
        R410="INPUT_AC PAD",
        R411="BUF PAD",
        C411="BUF PAD",
        C412="BUF ADC_AC",
        R412="ADC_AC ADC",
        R413="ADC GND",
        C413="AMP DAC",
        R414="LINE OP",
        R415="AMP FB",
        R416="LINE FB",
        R417="LINE LINE_ISOLATED",
        C414="LINE_ISOLATED WET",
        R418="WET GND",
        R419="BUF IP",
        C415="LINE FB",
    )
    vals = {}
    for ref, pins in expected.items():
        for ch, delta in (("L", 0), ("R", 20)):
            key = ref[0] + str(int(ref[1:]) + delta)
            assert nets(key) == [p if p == "GND" else p + "_" + ch for p in pins.split()]
            v = parts[key]["part"].split()[0]
            for suffix, scale in [("uF", 1e-6), ("pF", 1e-12), ("k", 1e3), ("", 1)]:
                if v.endswith(suffix):
                    value = float(v.removesuffix(suffix)) * scale
                    break
            assert vals.setdefault(ref, value) == value
    return vals


V = circuit()


def gains(mode, f, source, load, adc_load=20000, dac_r=100):
    # Phasors at the receiving load, relative to open-circuit generator.
    def cap(ref):
        return 1 / (2j * np.pi * f * V[ref])

    def par(a, b):
        return 1 / (1 / a + 1 / b)

    send = mode == "send"
    zin = V["R410"] + cap("C410")
    dry = 1 / (1 + source * (1 / load + 1 / zin))
    ri = par(V["R413"], adc_load)
    ro = par(V["R418"], load)
    fi = V["R411"] if send else par(V["R411"], V["R419"])
    fo = par(V["R416"], V["R414"]) if send else V["R416"]
    adc = -par(fi, cap("C411")) / (source + zin) * ri / (ri + V["R412"] + cap("C412"))
    dac = -par(fo, cap("C415")) / (V["R415"] + dac_r + cap("C413")) * ro / (ro + V["R417"] + cap("C414"))
    return dry, adc, dac


def sensitivity():
    results = []
    for mode in MODES:
        for source, load in [(0, 10000), (100, 10000), (600, 10000), (1000, 10000), (100, 47000)]:
            for scale in (1.0, 3.6 / math.sqrt(8)):
                dry, adc, dac = [abs(x) for x in gains(mode, 1000, source, load)]
                trim = dry * scale / (adc * dac)
                # At unity after calibration, before the line op amp and codec
                # analogue constraints. DAC scale held at 1 Vrms.
                ceiling = min(scale / adc * dry, 0.94 * dac)
                results.append(
                    dict(
                        mode=mode,
                        source_ohm=source,
                        load_ohm=load,
                        adc_full_scale_V=round(scale, 5),
                        unity_error_dB=bench.db(1 / trim),
                        ceiling_V=round(ceiling, 4),
                        headroom_dB=bench.db(ceiling / NOMINAL[mode]),
                    )
                )
    assert results[0]["ceiling_V"] == 6.6085 and results[10]["ceiling_V"] == 3.3042
    assert abs(results[1]["unity_error_dB"]) > 2 and results[6]["unity_error_dB"] > 0.5
    return results


def compile_host(tmp, root, lib, header):
    # Insert.h selects c09/firmware/Trim.h in C33 builds. Copy to an
    # isolated tree so even synthetic tests cannot change any profile.
    for name in ("c07", "c09"):
        (tmp / name / "firmware").mkdir(parents=True, exist_ok=True)
    shutil.copy(MODEL / "c07/firmware/Insert.h", tmp / "c07/firmware")
    (tmp / "c09/firmware/Trim.h").write_text(header)
    exe = tmp / "loop"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-DRMX_EMBEDDED_COMPRESSED_KERNELS=1",
            *["-DAFX_" + x for x in ("C07", "C08", "C09", "C15", "C33")],
            "-I",
            tmp / "c07/firmware",
            "-I",
            MODEL / "c09/firmware",
            "-I",
            root / "hardware/firmware/full_engine/include",
            "-I",
            root / "include",
            "-I",
            root,
            HERE / "host.cpp",
            lib,
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def process(exe, x, mode):
    blocks = x.astype("f").reshape(-1, 128, 2).transpose(0, 2, 1)
    data = subprocess.check_output([exe, mode], input=blocks.tobytes())
    raw = np.frombuffer(data, dtype="f").reshape(len(blocks), 513)
    assert np.isfinite(raw).all()

    def audio(i):
        return raw[:, i : i + 256].reshape(-1, 2, 128).transpose(0, 2, 1).reshape(-1, 2)

    return audio(0), audio(256), raw[:, -1]


def captures(exe):
    # Vary left and right DAC gains, with the sign swapped in SEND. Fixed
    # 100 ohm generator, 10k load and 3.6 Vpp ADC sensitivity scenario.
    rng = np.random.default_rng(2026)
    stimulus = bench.stimulus()
    spec = np.fft.rfft(stimulus, axis=0)
    f = np.fft.rfftfreq(len(stimulus), 1 / bench.FS)
    f[0] = 1e-5
    recordings = {}
    for mode in MODES:
        dry, adc, dac = gains(mode, f, 100, 10000)
        factor = NOMINAL[mode] * math.sqrt(2) / 0.125 / abs(dry[12000])
        baseline = np.fft.irfft(dry[:, None] * spec * factor, axis=0)
        signal = np.fft.irfft(adc[:, None] * spec * factor, axis=0) / 1.8
        pre, out, hi = process(exe, signal, mode)
        assert not hi.any() and np.max(abs(pre)) < 0.3
        analogue = np.fft.irfft(dac[:, None] * np.fft.rfft(out, axis=0), axis=0) * math.sqrt(2)
        analogue *= [1.01, 0.99] if mode == "master" else [0.99, 1.01]
        for view, y in (("dry", baseline), ("quiet", analogue), ("lit", analogue)):
            recordings[mode, view] = y / 4 + rng.normal(0, 2e-6, y.shape)
    return recordings


def check(root, lib, tmp):
    exe = compile_host(tmp, root, lib, (MODEL / "c09/firmware/Trim.h").read_text())
    rng = np.random.default_rng(5)
    raw = rng.uniform(-0.75, 0.75, (48000, 2)).astype("f")
    for mode in MODES:
        pre, out, hi = process(exe, raw, mode)
        assert np.array_equal(out[4800:], raw[4800 - 32 : -32]) and np.array_equal(pre, out)
        assert not hi.any()
    before = evaluate(captures(exe), 0.05, False)
    assert not before["hold_reasons"], before["hold_reasons"]
    trimmed = compile_host(tmp, root, lib, render(before))
    data = captures(trimmed)
    after = evaluate(data, 0.05, True)
    assert not after["hold_reasons"], after["hold_reasons"]

    def errors(report):
        return {
            m: [report["modes"][m]["measurements"]["quiet"][c]["gain_vs_dry_db"] for c in ("L", "R")]
            for m in MODES
        }

    assert max(abs(x) for pair in errors(after).values() for x in pair) < 0.001
    # Below the input warning threshold, the positive output correction can
    # already engage gain reduction. Check stereo linkage and retention.
    hot = raw.copy()
    hot[:4800] = [0.85, -0.425]
    hot[4800:] = [0.10, -0.05]
    pre, out, hi = process(trimmed, hot, "master")
    gain = before["modes"]["master"]["proposed_multiplier_LR"]
    assert hi[30] and np.max(np.abs(out)) <= 0.940001
    assert np.max(np.abs(out[:, 0] / gain[0] + 2 * out[:, 1] / gain[1])) < 1e-6
    release = 20 * np.log10(out[[5000, 9600, 28800], 0] / (0.1 * gain[0]))
    assert release[0] < release[1] < release[2] < 0
    return dict(
        status="Synthetic only. No measured trims or physical release.",
        sample_rate=48000,
        neutral_delay_samples=32,
        before_dB=errors(before),
        after_dB=errors(after),
        linked_reduction_dB=[round(float(x), 4) for x in release],
        scenarios=sensitivity(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=MODEL.parents[2])
    p.add_argument("--library", type=Path, required=True)
    p.add_argument("--save", action="store_true")
    a = p.parse_args()
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with tempfile.TemporaryDirectory() as d:
        result = check(a.root.resolve(), a.library.resolve(), Path(d))
    path = HERE / "simulation.json"
    if a.save:
        path.write_text(json.dumps(result, indent=2) + "\n")
    assert result == json.loads(path.read_text())
    print(result["status"], result["before_dB"], result["after_dB"])
