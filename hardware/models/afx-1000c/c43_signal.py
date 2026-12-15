"""Loaded passive pad, K2 corner cases and electrical comparison with C42."""

import itertools
import json
import math

import numpy as np
from c37_shop import table
from c42_signal import K, db, network
from c43_design import ROOT

R = (11300, 3010, 3010, 1500, 100000)
LIMITS = {"MAIN": 6.6085, "SEND": 3.3042}


def parallel(a, b):
    return a * b / (a + b)


def equivalent(mode, source, values=R, contact=0):
    # Open-circuit gain, then Thevenin resistance with the generator shorted.
    a, b, c, d, bleed = values
    a += source
    send = mode == "SEND"
    gain = (b + c if send else c) / (a + b + c)
    rout = parallel(a, b + c) if send else d + parallel(c, a + b)
    return gain, rout + contact, bleed


def transfer(mode, source, load, pf, f, values=R, contact=0):
    gain, r, bleed = equivalent(mode, source, values, contact)
    return gain / (1 + r * (1 / bleed + 1 / load + 2j * np.pi * f * pf * 1e-12))


def solve(mode, source, load, pf, f):
    # Independent nodal solution. Collapse the selected ideal contact.
    a, b, c, d, e = R
    y = np.zeros((4, 4), dtype=complex)

    def link(i, j, r):
        y[i, i] += 1 / r
        if j is not None:
            y[j, j] += 1 / r
            y[i, j] -= 1 / r
            y[j, i] -= 1 / r

    link(0, None, source + 1e-6)
    link(0, 1, a)
    link(1, 2, b)
    link(2, None, c)
    if mode == "MAIN":
        link(2, 3, d)
        out = 3
    else:
        # Open NC pin still attached to the end of R419.
        link(2, 3, d)
        out = 1
    link(out, None, e)
    link(out, None, load)
    y[out, out] += 2j * np.pi * f * pf * 1e-12
    # Remove the artificial source resistance from the solved generator voltage.
    v = np.linalg.solve(y, [1 / (source + 1e-6), 0, 0, 0])
    zin = v[0] * a / (v[0] - v[1])
    return v[out] / v[0] * zin / (source + zin), zin


def extremes():
    rows = []
    for signs, source, load in itertools.product(
        itertools.product((-1, 1), repeat=5), [0, 100, 600, 1000], [10000, 20000, 47000, math.inf]
    ):
        values = [
            v * (1 + s * (0.02 if i == 4 else 0.002)) for i, (s, v) in enumerate(zip(signs, R, strict=True))
        ]
        for contacts in itertools.product((0, 1), repeat=2):
            main, send = [
                abs(transfer(m, source, load, 0, 0, values, r)) for m, r in zip(LIMITS, contacts, strict=True)
            ]
            rows.append((db(send / main), main, send))
    result = dict(cases=len(rows))
    for k, column in zip(("step_dB", "main", "send"), zip(*rows, strict=True), strict=True):
        result[k] = [round(float(fun(column)), 6) for fun in (min, max)]
    assert 5.95 < result["step_dB"][0] < result["step_dB"][1] < 6.1
    for mode, vrms in LIMITS.items():
        gain = result[mode.lower()][1]
        peak = gain * vrms * math.sqrt(2)
        assert peak < 1.8
        result[mode + "_sine_Vpk"] = round(peak, 5)
    result["main_level_into_send_Vpk"] = round(result["send"][1] * LIMITS["MAIN"] * math.sqrt(2), 5)
    assert result["main_level_into_send_Vpk"] > 1.8
    return result


def study(save):
    data = {p["ref"]: p for p in json.loads((ROOT / "audio/components.json").read_text())}
    assert "U28" not in data

    def check(name, value, pins):
        p = data[name]
        assert p["part"].split()[0] == value and [q["net"] for q in p["pins"]] == pins, name

    check("K2", "IM21GR", "+5V NC_L ADC_L HI_L HI_R ADC_R NC_R K2_RETURN".split())
    for start, ch in [(410, "L"), (430, "R")]:
        for i, ohms, pins in [
            (0, R[0], "IN HI"),
            (1, R[1], "HI LO"),
            (2, R[2], "LO GND"),
            (9, R[3], "LO NC"),
            (3, R[4], "ADC GND"),
        ]:
            check(
                f"R{start + i}",
                f"{ohms / 1000:g}k",
                [n if n == "GND" else n + "_" + ch for n in pins.split()],
            )
    rows = []
    f = np.unique(np.append(np.geomspace(20, 20000, 513), 1000))
    mid = int(np.searchsorted(f, 1000))
    for mode, source, load, pf in itertools.product(
        LIMITS, [0, 100, 600, 1000], [10000, 20000, 47000], [0, 50, 100, 200, 500]
    ):
        h = transfer(mode, source, load, pf, f)
        for i in [0, mid, -1]:
            nodal, z = solve(mode, source, load, pf, f[i])
            np.testing.assert_allclose(nodal, h[i], rtol=1e-10)
            if i == mid:
                zin = abs(z)
        old, _, noise, *_ = network(f, "C42", mode, source, load, 30, pf)
        gain, r, e = equivalent(mode, source)
        # Thermal noise includes source and bleed, excludes noise of the ADC itself.
        rt = parallel(r, e)
        density = K * rt / abs(1 + rt * (1 / load + 2j * np.pi * f * pf * 1e-12)) ** 2

        def rms(x):
            return round(math.sqrt(np.trapezoid(x, f)) * 1e6, 5)

        # Coupling solely between wires, one driven, other source grounded.
        def coupled(mutual_pf):
            y = 1 / rt + 1 / load + 2j * np.pi * 20000 * pf * 1e-12
            m = 2j * np.pi * 20000 * mutual_pf * 1e-12
            return round(float(db(m / (m + y))), 3)

        rows.append(
            dict(
                mode=mode,
                source_ohm=source,
                adc_ohm=load,
                shunt_pF=pf,
                gain_1k=round(abs(h[mid]), 7),
                input_1k_ohm=round(zin, 1),
                change_from_C42_dB=round(db(h[mid] / old[mid]), 5),
                ripple_dB=round(max(abs(db(h / h[mid]))), 5),
                C42_noise_uVrms=rms(noise),
                noise_uVrms=rms(density),
                mutual_0_25pF_dB=coupled(0.25),
                mutual_5pF_dB=coupled(5),
            )
        )
    table(ROOT / "signal.csv", rows, save)
    result = dict(cases=len(rows), corners=extremes())
    for k in (
        "change_from_C42_dB",
        "input_1k_ohm",
        "noise_uVrms",
        "C42_noise_uVrms",
        "mutual_0_25pF_dB",
        "mutual_5pF_dB",
    ):
        result[k] = [float(fun(r[k] for r in rows)) for fun in (min, max)]
    result["worst_ripple_dB"] = {
        str(p): float(max(r["ripple_dB"] for r in rows if r["shunt_pF"] == p)) for p in (0, 50, 100, 200, 500)
    }
    return result
