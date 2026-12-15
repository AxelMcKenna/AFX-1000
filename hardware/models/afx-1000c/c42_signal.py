"""C41 and C42 dual-channel buffer sensitivity. Linear network, no silicon model."""

import itertools
import json
import math

import numpy as np
from c37_shop import table
from c42_design import BASE, ROOT

# Nominal unity frequency and phase margin at 5 V, differential R/C,
# common-mode C and white voltage/current noise examples, SI units.
CHIPS = {
    "C41": (10e6, 55, math.inf, 2e-12, 4e-12, 10e-9, 23e-15),
    "C42": (8e6, 47, 1e5, 9e-12, 3e-12, 7e-9, 0.5e-12),
}
K = 4 * 1.380649e-23 * 298.15


def population():
    for rev in CHIPS:
        d = {r["ref"]: r for r in json.loads((BASE / rev.lower() / "audio/components.json").read_text())}

        def check(ref, value, pins):
            assert d[ref]["part"].split()[0] == value, ref
            assert [q["net"] for q in d[ref]["pins"]] == pins.split(), ref

        ref = "BIAS_IN" if rev == "C41" else "VREF_2V5"
        check(
            "U28",
            "ADA4099-2BRZ" if rev == "C42" else "TLV9062IDR",
            f"BUF_L PAD_L {ref} GND {ref} PAD_R BUF_R +5V",
        )
        if rev == "C41":
            check("R542", "470", "VREF_2V5 BIAS_IN")
        else:
            assert "R542" not in d
        check("C400", "100nF", "+5V GND")
        check("R500", "9.1k", "+5V VREF_2V5")
        check("R60", "2.67k", "VREF_2V5 REF_SENSE")
        check("R501", "7.32k", "REF_SENSE GND")
        check("C502", "100uF", "VREF_2V5 GND")
        check("C503", "100nF", "VREF_2V5 GND")
        for delta, s in [(0, "L"), (20, "R")]:
            for ref, val, pins in [
                ("C410", "10uF", "INPUT_AC_* IN_*"),
                ("R410", "22.1k", "INPUT_AC_* PAD_*"),
                ("R411", "6.19k", "BUF_* PAD_*"),
                ("C411", "100pF", "BUF_* PAD_*"),
                ("R419", "6.19k", "BUF_* IP_*"),
                ("C412", "10uF", "BUF_* ADC_AC_*"),
                ("R412", "470" if rev == "C42" else "100", "ADC_AC_* ADC_*"),
                ("R413", "100k", "ADC_* GND"),
                ("R417", "100", "LINE_* LINE_ISOLATED_*"),
            ]:
                check(ref[0] + str(int(ref[1:]) + delta), val, pins.replace("*", s))


def network(f, rev, mode, source, load, extra_pf, adc_pf, unity=None, series=None, esl=20e-9):
    # Split the pair into even and odd modes. The shared noninverting
    # node moves only in the even mode. Use a two-pole open-loop response
    # normalized at unity. The ideal output ignores load-related phase loss.
    fu, pm, rd, cd, cc, en, inoise = CHIPS[rev]
    fu = unity or fu
    p2 = fu * np.tan(np.deg2rad(pm))
    s = 2j * np.pi * f
    a = 2 * np.pi * fu * np.hypot(1, fu / p2) / s / (1 + s / (2 * np.pi * p2))
    rf = 6190 if mode == "SEND" else 3095
    rs = 470 if rev == "C42" else 100
    yin = 1 / (22100 + source + 1 / (s * 10e-6))
    yd = 1 / rd + s * cd
    yf = 1 / rf + s * 100e-12
    ysum = yin + yd + yf + s * (cc + extra_pf * 1e-12)
    if series is None:
        series = 470 if rev == "C41" else 0
    zref = series + 0.15 + s * esl + 1 / (1 / 9100 + 1 / 9990 + s * 100.1e-6)
    yp = 1 / zref + 2 * (s * cc + yd)
    coupling = 2 * yd / yp
    zload = 1 / (1 / 1e5 + 1 / load + s * adc_pf * 1e-12)
    zout = rs + 1 / (s * 10e-6)
    out = zload / (zload + zout)
    modes = []
    for b in (coupling, 0):
        y = ysum - b * yd
        loop = a * (1 - b) * yf / y
        # Nodal output per ampere injected at the summing node, and
        # per volt of amplifier input noise.
        trans = -a * (1 - b) / (y * (1 + loop))
        vnoise = a / (1 + loop)
        modes.append((loop, trans, vnoise))
    (_, te, ve), (_, to, vo) = modes
    buf = (te + to) * yin / 2
    bleed = (te - to) * yin / 2
    # Per-channel independent noise is halved in each mode. Common bias
    # noise includes both positive input current sources and divider loss.
    density = (abs(te) ** 2 + abs(to) ** 2) / 2 * (K * (yin.real + 1 / rf) + inoise**2)
    density += (abs(ve) ** 2 + abs(vo) ** 2) / 2 * en**2
    density += abs((ve + te * yd) / yp) ** 2 * (K * (1 / zref).real + 2 * inoise**2)
    adc_noise = (density + K * rs) * abs(out) ** 2 + K / 1e5 * abs(1 / (1 / zout + 1 / zload)) ** 2
    return buf * out, bleed * out, adc_noise, out, [m[0] for m in modes]


def db(x):
    return 20 * np.log10(abs(x))


def margin(loop):
    (i,) = np.flatnonzero(np.diff(abs(loop) > 1))
    return min(180 + np.angle(loop[i : i + 2], deg=True))


def independent_solve():
    """Check the even/odd reduction against direct equations for both channels."""
    for rev, mode, f in itertools.product(CHIPS, ("MAIN", "SEND"), (20, 1000, 20000, 1e6, 6e6, 9e6)):
        fu, pm, rd, cd, cc, *_ = CHIPS[rev]
        jw = 2j * np.pi * f
        # Nodes: common bias, left minus, left output, left ADC,
        # right minus, right output, right ADC. Left source = 1 V.
        y = np.zeros((7, 7), complex)
        rhs = np.zeros(7, complex)
        bias = (470 if rev == "C41" else 0) + 0.15 + jw * 20e-9 + 1 / (1 / 9100 + 1 / 9990 + jw * 100.1e-6)
        y[0, 0] = 1 / bias
        for node in (1, 4):
            buf = node + 1
            adc = node + 2

            def link(i, j, a):
                y[i, i] += a
                y[j, j] += a
                y[i, j] -= a
                y[j, i] -= a

            link(0, node, 1 / rd + jw * cd)
            y[0, 0] += jw * cc
            y[node, node] += jw * (cc + 30e-12) + 1 / (22200 + 1 / (jw * 1e-5))
            link(node, buf, 1 / 6190 + jw * 100e-12)
            if mode == "MAIN":
                link(node, buf, 1 / 6190)
            link(buf, adc, 1 / ((100 if rev == "C41" else 470) + 1 / (jw * 1e-5)))
            y[adc, adc] += 1 / 20000 + 1 / 100000 + jw * 500e-12
            y[buf, :] = 0
            y[buf, 0] = -1
            y[buf, node] = 1
            phase = np.deg2rad(pm)
            y[buf, buf] = 1j * f / fu * (np.sin(phase) + 1j * f / fu * np.cos(phase))
        rhs[1] = 1 / (22200 + 1 / (jw * 1e-5))
        adc = np.linalg.solve(y, rhs)[[3, 6]]
        calc = network(f, rev, mode, 100, 20000, 30, 500)[:2]
        np.testing.assert_allclose(adc, calc, rtol=1e-6, atol=1e-13)


def study(save):
    population()
    independent_solve()
    rows = []
    alternate = []
    freq = np.geomspace(20, 20000, 1025)
    stability = np.geomspace(1e4, 1e8, 4001)
    cases = itertools.product(
        ("MAIN", "SEND"), (0, 100, 600, 1000), (10000, 20000, 47000), (0, 30, 60), (0, 500)
    )
    for mode, src, load, pad, cable in cases:
        values = {}
        for rev in CHIPS:
            args = (rev, mode, src, load, pad, cable)
            h, bleed, noise, out, _ = network(freq, *args)
            h1 = network(1000, *args)[0]
            v = 1.8 / abs(out)
            # Buffer signal current including feedback impedance at virtual
            # ground and the load. Summing magnitudes avoids cancellation.
            rf = 6190 if mode == "SEND" else 3095
            current = v * abs(1 / rf + 2j * np.pi * freq * 100e-12) + 1.8 * abs(
                1 / load + 1 / 1e5 + 2j * np.pi * freq * cable * 1e-12
            )
            margins = [
                margin(loop)
                for fu in ([5e6, 6.75e6, 8e6] if rev == "C42" else [7e6, 10e6])
                for esl in (5e-9, 40e-9)
                for loop in network(stability, *args, unity=fu, esl=esl)[-1]
            ]
            if rev == "C42" and load == 20000 and cable == 0:
                alternate.extend(
                    margin(loop)
                    for fu in (5e6, 6.75e6, 8e6)
                    for esl in (5e-9, 40e-9)
                    for loop in network(stability, *args, unity=fu, series=470, esl=esl)[-1]
                )
            values[rev] = (h1, h)
            rows.append(
                dict(
                    revision=rev,
                    mode=mode,
                    source_ohm=src,
                    adc_ohm=load,
                    pad_pF=pad,
                    cable_pF=cable,
                    change_1k_dB=round(db(h1 / values["C41"][0]), 5),
                    ripple_dB=round(max(abs(db(h / h1))), 5),
                    buffer_Vpk=round(max(v), 5),
                    peak_mA=round(max(current) * 1000, 5),
                    max_slew_V_us=round(max(2 * np.pi * freq * v) * 1e-6, 5),
                    phase_deg=round(min(margins), 4),
                    bias_feedthrough_dB=round(max(db(bleed / h)), 3),
                    adc_noise_uVrms=round(np.sqrt(np.trapezoid(noise, freq)) * 1e6, 5),
                )
            )
    active = [r for r in rows if r["revision"] == "C42"]
    assert len(active) == 144
    assert all(math.isfinite(v) for r in rows for v in r.values() if not isinstance(v, str))
    table(ROOT / "signal.csv", rows, save)

    def span(records, key):
        v = [r[key] for r in records]
        return [min(v), max(v)]

    assert min(alternate) < 35 < 45 < min(r["phase_deg"] for r in active)
    assert max(r["max_slew_V_us"] for r in active) < 0.25 and max(r["ripple_dB"] for r in active) < 0.05
    return {"ADA4099_with_470_reference_min_deg": round(min(alternate), 4)} | {
        rev: {key: span([r for r in rows if r["revision"] == rev], key) for key in list(rows[0])[6:]}
        for rev in CHIPS
    }


if __name__ == "__main__":
    print(study(False))
