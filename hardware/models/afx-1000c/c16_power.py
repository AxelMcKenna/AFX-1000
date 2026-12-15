"""C16 supervisor limits from the exported KiCad values. Circuit assumptions are test gates."""

import itertools
import math

from hardware.electronics.common.netlists import number

# TPS3808 fixed versions, VIT <= 3.3 V, full temperature accuracy and max hysteresis.
LOW = 1.67 * 0.985
HIGH = 1.67 * 1.015 * 1.025
# Datasheet 1.7 uA typical at 6.5 V. Qualify both signs of the assumed limit in hardware.
SENSE = 2e-6


def limits(parts, window=False):
    def v(ref):
        return number(parts[ref].findtext("value"))

    def corners(refs):
        names = refs.split()
        for scales in itertools.product((0.998, 1.002), repeat=len(names)):
            yield tuple(v(r) * s for r, s in zip(names, scales, strict=True))

    def rounded(**d):
        return {key: round(value, 6) for key, value in d.items()}

    def divider(top, bottom, current, level):
        return level * (1 + top / bottom) + top * current

    def switch(top, bottom):
        return divider(top, bottom, -SENSE, LOW), divider(top, bottom, SENSE, HIGH)

    u26 = [switch(a, b) for a, b in corners("R57 R58")]
    v5 = rounded(min_trip_V=min(t for t, r in u26), max_rising_V=max(r for t, r in u26))
    assert v5["min_trip_V"] > 4.3 and v5["max_rising_V"] < 4.70
    # R60 + R501 replace a single 10k lower bias arm. R60 is above the sense tap.
    u32 = []
    for a, b, c in corners("R500 R60 R501"):
        down, up = switch(b, c)
        vref = (4.75 / a - 10e-6 - SENSE * c / (b + c)) / (1 / a + 1 / (b + c))
        u32.append((down, up, vref, vref - up))
    lower = v("R60") + v("R501")
    ref = rounded(
        min_trip_V=min(x[0] for x in u32),
        max_rising_V=max(x[1] for x in u32),
        min_VREF_V=min(x[2] for x in u32),
        min_release_margin_V=min(x[3] for x in u32),
        nominal_at_5V1_V=5.1 * lower / (v("R500") + lower),
        c15_at_5V1_V=5.1 * 10000 / (v("R500") + 10000),
    )
    assert ref["min_release_margin_V"] > 0.04 and ref["min_trip_V"] > 2.20
    assert abs(ref["nominal_at_5V1_V"] - ref["c15_at_5V1_V"]) < 0.002

    # A24 and VMID each have their own supervisor. U34 holds MR low on U33.
    u33 = [switch(a, b) for a, b in corners("R59 R54")]
    if window:
        # C17 has equal arms from SHUNT and VMID. With the inputs tied
        # together each threshold sees their parallel equivalent.
        assert v("R53") == v("R71") and v("R51") == v("R72")
        u34 = [
            (divider(a / 2, b, -25e-9, 0.387), divider(a / 2, b, 25e-9, 0.404)) for a, b in corners("R53 R63")
        ]
    else:
        u34 = [switch(a, b) for a, b in corners("R53 R63")]
    line = rounded(min_trip_V=min(t for t, r in u33), max_rising_V=max(r for t, r in u33))
    mid = rounded(min_trip_V=min(t for t, r in u34), max_rising_V=max(r for t, r in u34))
    assert line["max_rising_V"] < 22.0 and line["min_trip_V"] > 20
    # TI SLVS543S 6.12. Budget 34 mV temperature deviation, 27 mV
    # VKA effect to 12.5 V, 6.5 uA reference and 25 mV load variation.
    input_limit = 25e-9 if window else SENSE
    high_divider = 0.998 * (v("R65") + v("R66")) if window else math.inf
    cases = []
    for a, b, c, d, m, g in corners("R51 R52 R61 R62 R53 R63"):
        if window:
            a /= 2  # Equal parallel feed resistors at their common extremes.
        for lo in (True, False):
            shunt = ((2.483 - 0.034 - 0.027) if lo else (2.507 + 0.034)) * (1 + c / d)
            shunt += -0.025 if lo else 0.025 + c * 6.5e-6
            assert shunt < 12.5 and 0.5 * (1 + c / d) < 2.4
            mid_load = (35e-6 if lo else 0) + (input_limit if lo else -input_limit) * g / (m + g)
            vm = (shunt - b * mid_load) / (1 + b / (m + g))
            if window:
                # Bound MID_SENSE by 0..0.5 V under normal regulation. Use
                # 20 nA for the downstream filter insulation and input load.
                vm = (shunt + b * ((0 if lo else 0.5) / m - (35.02e-6 if lo else -20e-9))) / (1 + b / m)
            # Hold the highest reference and the greatest steady midpoint load
            # until the assumed end of transfer. Includes divider current.
            last = line["min_trip_V"] - 0.026 * 0.005 / (0.8 * v("C54"))
            ik = (last - shunt) / a - shunt / (c + d) - 6.5e-6 - shunt / (m + g) - 35e-6 - SENSE
            if window:
                ik -= shunt / high_divider + 15e-9 + shunt / (v("R71") * 0.998)
                ik -= shunt / m - shunt / (m + g) + 20e-9
            # Upper bound on R51 dissipation charging a discharged C51.
            z = 1 / (1 / b + 1 / (c + d) + 1 / high_divider)
            if window:
                z = 1 / (1 / z + 1 / (v("R71") * 0.998))
            watts = ((24.96 + z * 6.5e-6) / (a + z)) ** 2 * a
            cases.append((vm, shunt, ik, watts, (24.96 - shunt) / a))
    low = min(r[0] for r in cases)
    high = max(r[0] for r in cases)
    # 6.6085 Vrms delivered in MAIN, 2% series loss, 300 mV amplifier reserve.
    swing = 6.6085 * math.sqrt(2) * 1.02 + 0.30
    timing = (line["min_trip_V"] - high - 0.30 - math.sqrt(2) * 1.228 * 1.02) * 0.8 * v("C54") / 0.026
    reference = rounded(
        corners=len(cases),
        min_VMID_V=low,
        max_VMID_V=high,
        min_shunt_V=min(r[1] for r in cases),
        max_shunt_V=max(r[1] for r in cases),
        min_release_margin_V=low - mid["max_rising_V"],
        max_R51_W=max(r[3] for r in cases),
        min_A24_after_5ms_V=last,
        min_cathode_after_5ms_mA=min(r[2] for r in cases) * 1000,
        max_R51_mA=max(r[4] for r in cases) * 1000,
        min_MAIN_window_ms=1000 * timing,
        MAIN_full_scale_margin_V=min(low, 22.1 - high) - swing,
    )
    assert reference["min_release_margin_V"] > 0.25 and reference["max_R51_W"] < 0.075
    assert reference["min_cathode_after_5ms_mA"] > 1 and timing > 0.005
    assert reference["MAIN_full_scale_margin_V"] > 0
    return dict(sense_limit_uA=SENSE * 1e6, U26=v5, U32=ref, U33=line, U34=mid, U36=reference)


def update(power, parts, window=False):
    power["supervisor"] = limits(parts, window)

    # Recompute the load estimate for the new resistor network. The power
    # screen already includes the 26 mA acceptance limit at D24.
    def r(name):
        return number(parts[name].findtext("value"))

    peak = 24.96 / 2
    load = 2 * peak * (1 / 9900 + 1 / 10000 + 1 / (18250 * 0.999) + 2 * math.pi * 20000 * (15 + 100) * 1e-12)
    current = (
        0.010
        + power["supervisor"]["U36"]["max_R51_mA"] * 0.001
        + 24.96 / (0.998 * (r("R59") + r("R54")))
        + load
        + 2 * 35e-6
    )
    power["line_rail"]["load_example_mA"] = round(current * 1000, 6)
    assert current < 0.026
    # Additional 5 V divider current compared with C15. Preserve the previous
    # peripheral budget and include extra sense loading separately.
    extra = (
        0.0005
        + 5.25 / (0.998 * (r("R57") + r("R58")))
        + 5.25 / (0.998 * (r("R500") + r("R501") + r("R60")))
        - 5.25 / (9100 + 10000)
        - 5.25 / 110000
        + 2 * SENSE
    )
    power["assumed_input_A"] = round(power["assumed_input_A"] + extra, 6)
    power["remaining_path_ohms_at_45mOhm_U1"] = round(0.35 / power["assumed_input_A"] - 0.045, 6)
