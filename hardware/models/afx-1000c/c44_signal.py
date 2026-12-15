"""C44 passive input. Fault sweep, SPICE comparison and input-referred audio estimates."""

import csv
import itertools
import json
import math
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from c37_shop import table
from c44_design import BANKS, ROOT

VALUES = (2670,) * 5 + (11300,) * 5
VPK = 6.6085 * math.sqrt(2)
FAULTS = [("none", None)] + list(itertools.product(("open", "short"), range(10)))


def population(root=ROOT):
    parts = {p["ref"]: p for p in json.loads((root / "audio/components.json").read_text())}
    assert {"K2", "R540", "U28", "R413", "R433"}.isdisjoint(parts)
    for ch, start in BANKS.items():
        nodes = [f"{s}_{ch}" for s in ["IN", "ATT1", "ATT2", "ATT3", "ATT4", "ADC"]]
        for i, ohm in enumerate(VALUES):
            part = parts[f"R{start + i}"]
            assert part["part"] == f"{ohm / 1000:g}k 0.1%"
            assert [q["net"] for q in part["pins"]] == (nodes[i : i + 2] if i < 5 else [nodes[-1], "GND"])
        for node in nodes[1:]:
            count = sum(q["net"] == node for part in parts.values() for q in part["pins"])
            assert count == (7 if node == nodes[-1] else 2)
    assert [p["net"] for p in parts["K3"]["pins"]] == [
        "+5V",
        None,
        "FB_L",
        "OP_L",
        "OP_R",
        "FB_R",
        None,
        "K3_RETURN",
    ]
    assert {q["net"] for q in parts["R541"]["pins"]} == {"GAIN_LOW", "K3_RETURN"}
    assert parts["R541"]["part"].startswith("82 ")


def damaged(row, fault, index):
    values = list(row)
    if index is not None:
        values[index] = math.inf if fault == "open" else 0
    return values


def gain(values, source=0, load=math.inf, pf=0, f=0):
    if not all(values[5:]) or math.inf in values[:5]:
        return 0j
    y = sum(1 / r for r in values[5:]) + 1 / load + 2j * math.pi * f * pf * 1e-12
    return 1 / (1 + (source + sum(values[:5])) * y)


def corners(save):
    rows = []
    for fault, index in FAULTS:
        peaks = []
        for signs in itertools.product((-1, 1), repeat=10):
            v = damaged([r * (1 + s * 0.002) for r, s in zip(VALUES, signs, strict=True)], fault, index)
            peaks.append(VPK * abs(gain(v)))
        rows.append(
            dict(
                fault=fault,
                left="-" if index is None else f"R{600 + index}",
                right="-" if index is None else f"R{610 + index}",
                cases=len(peaks),
                min_Vpk=round(min(peaks), 7),
                max_Vpk=round(max(peaks), 7),
            )
        )
    table(ROOT / "corners.csv", rows, save)
    worst = max(r["max_Vpk"] for r in rows)
    assert worst + 0.1 < 1.8
    double = VPK * abs(gain([2670] * 5 + [11300] * 3 + [math.inf] * 2))
    assert double > 1.8 and abs(gain([2670] * 5 + [math.inf] * 5)) == 1
    # dBu references 0.775 Vrms. A sine's crest factor is not a music peak bound.
    sources = []
    for dbu in (4, 12, 16, 18, 19, 20, 22, 24):
        peak = 0.775 * 10 ** (dbu / 20) * math.sqrt(2)
        good = peak * rows[0]["max_Vpk"] / VPK
        bad = peak * worst / VPK
        sources.append(
            dict(
                sine_dBu=dbu,
                source_Vpk=round(peak, 5),
                healthy_Vpk=round(good, 5),
                single_fault_Vpk=round(bad, 5),
                single_fault_margin_after_100mV_offset_V=round(1.7 - bad, 5),
            )
        )
    table(ROOT / "sources.csv", sources, save)
    assert sources[3]["single_fault_Vpk"] < 1.7 < sources[4]["single_fault_Vpk"]
    assert sources[5]["healthy_Vpk"] < 1.8 < sources[5]["single_fault_Vpk"]
    return dict(
        cases=sum(r["cases"] for r in rows),
        max_Vpk=worst,
        healthy_max_Vpk=rows[0]["max_Vpk"],
        two_returns_open_nominal_Vpk=round(double, 6),
        all_returns_lost_Vpk=round(VPK, 6),
        max_source_peak_for_100mV_offset=round(1.7 * VPK / worst, 5),
    )


def runs():
    return itertools.product(
        FAULTS, ((0, 1e12, 100), (100, 20000, 100), (600, 10000, 500), (1000, 47000, 200))
    )


def transient(case):
    (fault, index), (rs, load, pf) = case
    # Worst-direction tolerance, physical resistor chain and independent shunts.
    # Use finite substitutes for ideal shorts and opens for numerical conditioning.
    resistors = damaged([r * (0.998 if i < 5 else 1.002) for i, r in enumerate(VALUES)], fault, index)
    lines = [
        "C44 single channel pin voltage, no silicon clamps",
        f"Vmix gen 0 SIN(0 {VPK} 1k)",
        f"Rsource gen n0 {max(rs, 1e-4)}",
        f"Rload n5 0 {load}",
        f"Clead n5 0 {pf}p",
    ]
    for i, r in enumerate(resistors):
        nodes = f"n{i} n{i + 1}" if i < 5 else "n5 0"
        lines.append(f"R{600 + i} {nodes} {max(1e-4, min(r, 1e12))}")
    lines.extend(
        [
            ".options reltol=1e-7 abstol=1e-12",
            ".tran .5u 3m 0 .5u",
            ".meas tran positive MAX v(n5) FROM=1m TO=3m",
            ".meas tran negative MIN v(n5) FROM=1m TO=3m",
            ".end",
        ]
    )
    with tempfile.TemporaryDirectory() as temp:
        file = Path(temp) / "pin.cir"
        file.write_text("\n".join(lines) + "\n")
        p = subprocess.run(["ngspice", "-b", file], text=True, capture_output=True, check=True)
    log = p.stdout + p.stderr
    assert "aborted" not in log.lower()
    peaks = [
        float(re.search("^" + key + r"\s*=\s*([-\d.e+]+)", log, re.M | re.I)[1])
        for key in ("positive", "negative")
    ]
    return dict(
        fault=fault,
        index=index if index is not None else "-",
        source_ohm=rs,
        load_ohm=load,
        cable_pF=pf,
        positive_V=peaks[0],
        negative_V=peaks[1],
    )


def check_spice(save, spice):
    path = ROOT / "transient.csv"
    if spice:
        with ThreadPoolExecutor(4) as pool:
            fresh = list(pool.map(transient, runs()))
        if save:
            table(path, fresh, True)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    for i, (((fault, index), (rs, load, pf)), r) in enumerate(zip(runs(), rows, strict=True)):
        assert list(r.values())[:5] == [
            fault,
            "-" if index is None else str(index),
            str(rs),
            str(load),
            str(pf),
        ]
        v = damaged([2670 * 0.998] * 5 + [11300 * 1.002] * 5, fault, index)
        peak = VPK * abs(gain(v, rs, load, pf, 1000))
        for key, expected in [("positive_V", peak), ("negative_V", -peak)]:
            observed = float(r[key])
            assert math.isclose(observed, expected, abs_tol=2e-6, rel_tol=1e-4), (i, observed, expected)
            if spice:
                assert math.isclose(observed, fresh[i][key], abs_tol=2e-6, rel_tol=1e-4)
    return dict(
        runs=len(rows),
        highest_V=max(float(r["positive_V"]) for r in rows),
        lowest_V=min(float(r["negative_V"]) for r in rows),
    )


def db(x):
    return 20 * math.log10(abs(x))


def levels(save):
    rows = []
    for source, load, pf in itertools.product(
        (0, 100, 600, 1000), (10000, 20000, 47000), (50, 100, 200, 500)
    ):
        h = abs(gain(VALUES, source, load, pf, 1000))
        high = abs(gain(VALUES, source, load, pf, 20000))
        z = 1 / (5 / 11300 + 1 / load)
        rin = 13350 + z
        rout = 1 / (1 / (source + 13350) + 5 / 11300)
        # Thermal-noise upper estimate for this passive network alone,
        # neglecting attenuation by cable capacitance. Include the source.
        noise = math.sqrt(4 * 1.380649e-23 * 298.15 * rout * 19980) * load / (load + rout)
        dry = 1 / (1 + source * (1 / 10000 + 1 / rin))
        dry_ref = 10000 / (10000 + source)
        rows.append(
            dict(
                source_ohm=source,
                adc_ohm=load,
                cable_pF=pf,
                gain_1k=round(h, 7),
                input_ohm=round(rin, 2),
                output_ohm=round(rout, 2),
                extra_dry_loss_dB=round(db(dry / dry_ref), 5),
                response_20k_dB=round(db(high / h), 6),
                thermal_uV=round(noise * 1e6, 6),
            )
        )
    table(ROOT / "levels.csv", rows, save)
    nominal = next(r for r in rows if (r["source_ohm"], r["adc_ohm"], r["cable_pF"]) == (100, 20000, 100))
    previous = list(csv.DictReader((ROOT.parent / "c43/signal.csv").read_text().splitlines()))
    changes = {}
    comparisons = []
    for mode, v in [("MAIN", 1.2283), ("SEND", 0.3162)]:
        old = next(
            r
            for r in previous
            if r["mode"] == mode
            and [r[k] for k in ("source_ohm", "adc_ohm", "shunt_pF")] == ["100", "20000", "100"]
        )
        changes[mode] = round(db(nominal["gain_1k"] / float(old["gain_1k"])), 4)
        for rev, stage, thermal, multiplier in [
            ("C43", float(old["gain_1k"]), float(old["noise_uVrms"]), 1),
            ("C44", nominal["gain_1k"], nominal["thermal_uV"], 2 if mode == "SEND" else 1),
        ]:
            for assumed_noise in [5, 10, 30]:
                adc = v * stage
                # Illustrative 1 Vrms converter full scale. C44 SEND clips at
                # 0.5 normalized peak in software, prior to the output guard.
                comparisons.append(
                    dict(
                        revision=rev,
                        mode=mode,
                        input_Vrms=v,
                        assumed_adc_noise_uV=assumed_noise,
                        pin_mVrms=round(1000 * adc, 4),
                        dsp_rms_relative_to_full_scale_sine=round(adc * multiplier, 6),
                        input_snr_dB=round(db(adc * 1e6 / math.hypot(thermal, assumed_noise)), 3),
                        headroom_to_dsp_full_scale_dB=round(-db(adc * multiplier), 3),
                    )
                )
    table(ROOT / "noise.csv", comparisons, save)
    return dict(
        load_cases=len(rows),
        nominal=nominal,
        worst_20k_dB=min(r["response_20k_dB"] for r in rows),
        worst_extra_dry_dB=min(r["extra_dry_loss_dB"] for r in rows),
        old_main_change_dB=changes["MAIN"],
        old_send_change_dB=changes["SEND"],
    )


def study(save, spice):
    population()
    return dict(corners=corners(save), spice=check_spice(save, spice), levels=levels(save))
