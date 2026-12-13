"""C04 source intervals from exported values. All errors are design allocations."""

from itertools import product
from math import pi, sqrt

from hardware.electronics.power_distribution.p03 import analysis, models

# Rail name, upper feedback arm, lower/injection resistor, compensation, drive, SET bypass
LOOPS = {
    "P19": (("R20",), "R22", "C34", "R23", "C35"),
    "P12": (("R25",), "R27", "C39", "R28", "C40"),
    "N19": (("R34", "R35"), "R36", "C49", "R37", "C50"),
    "N12": (("R39", "R40"), "R41", "C54", "R42", "C55"),
}


def signs(n):
    return product((-1, 1), repeat=n)


def check_sources(parts, pins, *, raw_check=None):
    def r(ref):
        if ref.startswith("L"):
            token = parts[ref].findtext("value").split()[0]
            assert token.endswith("uH")
            return float(token[:-2]) * 1e-6
        return models.value(parts, ref)

    assert pins["U21"]["6"] == "P03_REF5" and pins["U506"]["6"] == "MON_REF_2V5"
    for ref, end in [("R17", "PREF_FILTER"), ("R19", "INV_REF"), ("R240", "P03_REF_FILTER")]:
        assert pins[ref] == {"1": "P03_REF5", "2": end}
    for pin in ("3", "5"):
        assert pins["U6"][pin] == "AGND" and pins["U5"][pin] == "PREF_FILTER"
    for rail, (top, base, cc, rd, cs) in LOOPS.items():
        end = "INV_REF" if rail.startswith("N") else "AGND"
        assert pins[base] == {"1": rail + "_FB", "2": end}
        node = rail + "_SET"
        for ref in top:
            assert pins[ref]["1"] == node
            node = pins[ref]["2"]
        assert node == rail + "_FB"
        assert set(pins[cc].values()) == {rail + "_DRIVE", node}
        assert set(pins[rd].values()) == {rail + "_DRIVE", rail + "_SET"}
        assert set(pins[cs].values()) == {rail + "_SET", "AGND"}

    five, terms = analysis.source_bounds(parts)
    # ADR4550 B Table 6 quotes ppm per mA. P03 multiplies by amperes.
    # Rebudget for 1 mA and enclose the gain and R240/R244 error products.
    terms["reference_symmetric_terms_v"]["load"] = 5 * 80e-6 * 1.0
    extra = 5 * 80e-6 * 1.002 + 2e-6
    five["ANA"] = [five["ANA"][0] - extra, five["ANA"][1] + extra]
    ref_error = sum(
        v
        for k, v in terms["reference_symmetric_terms_v"].items()
        if k not in ("opamp_offset", "positive_bias")
    )
    # Add a 0.5 mV distribution allocation from U21 to the two high-voltage filters.
    ref_error += 0.0005
    vos = 350e-6
    ib = 5e-9
    leakage = 100e-9
    rows = {}

    def record(name, interval, nominal, window, reserve, **extra):
        lo, hi = interval
        room = lo - window[0] - reserve
        high = window[1] - hi - reserve
        assert min(room, high) > 0, (name, lo, hi)
        rows[name] = dict(
            nominal_magnitude_v=nominal,
            source_magnitude_v=interval,
            target_magnitude_v=window,
            dynamic_and_return_reserve_v=reserve,
            remaining_drop_v=room,
            remaining_rise_v=high,
            **extra,
        )

    record("DIG", five["DIG"], 5.02745, [4.9, 5.1], 0.022)
    record("ANA", five["ANA"], 5.006, [4.975, 5.025], 0.0035)
    loads = []
    for name, (top, base, cc, rd, cs) in LOOPS.items():
        neg = name.startswith("N")
        target = float(name[1:])
        rt = sum(r(k) for k in top)
        rb = r(base)
        # P03 SET-to-OUT error budgets, separate from the driver and ratio.
        ldo = 0.006 if neg else 0.015 if name == "P12" else 0.012
        values = []
        if neg:
            other = r("R41" if base == "R36" else "R36")
            # Both virtual grounds load the same filter. Solve KCL including
            # their separate offsets, the common filter and its leakage.
            for e, t, b, o, f, u, v, i, l, h in signs(10):
                a = rb * (1 + b * 0.001)
                second = other * (1 + o * 0.001)
                rs = r("R19") * (1 + f * 0.001)
                ref = 5 + e * ref_error
                node = (ref / rs + u * vos / a + v * vos / second + l * leakage) / (
                    1 / rs + 1 / a + 1 / second
                )
                loads.append((ref - node) / rs)
                values.append(((node - u * vos) / a + i * ib) * rt * (1 + t * 0.001) - u * vos + h * ldo)
            nominal = 5 * rt / rb / (1 + r("R19") * (1 / rb + 1 / other))
        else:
            for e, t, b, f, u, i, l, h in signs(8):
                a = rt * (1 + t * 0.001)
                ref = 5 + e * ref_error + u * vos + l * (2 * ib + leakage) * r("R17") * (1 + 0.001 * f)
                values.append(ref * (1 + a / (rb * (1 + 0.001 * b))) + i * ib * a + h * ldo)
            nominal = 5 * (1 + rt / rb)
        # Ideal amplifier, no LDO dynamics. Closed-loop characteristic
        # 1 + s Cc (Rt + Rd) + s^2 Cc Rt Rd Cs. No phase margin inferred.
        damping = []
        poles = []
        for a, b, c, d in signs(4):
            rt1 = rt * (1 + a * 0.001)
            rd1 = r(rd) * (1 + b * 0.03)
            cc1 = r(cc) * (1 + c * 0.05)
            cs1 = r(cs) * (0.5 if d < 0 else 1.2)
            tau = cc1 * (rt1 + rd1)
            q = cc1 * rt1 * rd1 * cs1
            damping.append(tau / (2 * sqrt(q)))
            assert tau * tau > 4 * q
            poles.append(2 / (tau + sqrt(tau * tau - 4 * q)) / (2 * pi))
        record(
            name,
            [min(values), max(values)],
            nominal,
            [target * 0.99, target * 1.01],
            0.015,
            dc_corners=len(values),
            ideal_slow_pole_hz=[min(poles), max(poles)],
            minimum_ideal_damping=min(damping),
        )
    # Worst-case DC allocation for U24, both filters and U21 output bypass.
    load = max(loads) + 2 * ib + leakage + 110e-9 + leakage
    assert load < 0.001
    aux = models.auxiliary(parts)["source_interval_v"]
    assert aux[0] > 2.5 and aux[1] < 2.7
    pos = models.source_valid(parts)
    neg = models.negative_monitor(parts)
    assert pos["pg_release_below_9v8"] and neg["off_inputs_respect_absolute_screen"]
    assert neg["maximum_reference_load_a"] < neg["reference_source_rating_a"]
    rising = pos["ltc2910_positive_presence_rising_v"]
    for name in ("DIG", "ANA", "P12", "P19"):
        assert rising[name][1] < rows[name]["source_magnitude_v"][0]
    for name in ("N12", "N19"):
        assert neg["negative" + name[1:] + "_presence_magnitude_v"][1] < rows[name]["source_magnitude_v"][0]
    return dict(
        rails=rows,
        aux_v=aux,
        reference_error_with_distribution_v=ref_error,
        shared_reference_max_steady_load_a=load,
        reference_load_budget_a=0.001,
        negative_monitor=neg,
        positive_monitor=rising,
        raw=(raw_check or raw_screen)(r, rows),
        physical_acceptance=False,
    )


def raw_screen(r, rows):
    """P03 raw DC corner basis, using C04's actual single-resistor dividers."""
    result = {}
    for name, top, bottom, bleed in [
        ("P19", "R1", "R3", "R24"),
        ("P12", "R44", "R45", "R29"),
        ("N19", "R5", "R4", "R38"),
        ("N12", "R47", "R46", "R43"),
    ]:
        neg = name.startswith("N")
        high = name.endswith("19")
        values = []
        for vin in (9.8, 13.2):
            for e, a, b, c, d in signs(5):
                ref = 1 + e * (0.013 + 0.0008 * abs(vin - 3) + 0.002 * 0.68)
                rt = r(top) * (1 + 0.001 * a)
                gain = rt / (r(bottom) * (1 + 0.001 * b))
                values.append(ref * (gain if neg else 1 + gain) + c * 0.003 * (1 + gain) + d * 100e-9 * rt)
        lo, hi = min(values) - 0.05, max(values) + 0.05
        out = rows[name]["source_magnitude_v"][1]
        margin = lo - out - (0.45 if neg else 2)
        assert margin > 0
        # Reserve 3 mA for a controller, 0.2 mA each for presence and SET,
        # 22.5 mA LT3090 ground current, 3 mA for each dual on its 22 V feed.
        load = (0.026 if high else 0.151) + out / (r(bleed) * 0.97) + 0.003 + 0.0004
        load += (0.0225 if neg else 0) + (0.003 if high else 0) + hi / (r(top) * 0.999)
        result[name] = dict(
            raw_magnitude_v=[lo, hi], headroom_after_dropout_v=margin, estimated_raw_current_a=load
        )
        if neg:
            duty = (hi + 1) / (9.8 + hi + 1)
            peak = load * (1 + hi / (9.8 * 0.75)) + 9.8 * duty / (68e-6 * 0.8 * 1e6)
            result[name].update(cuk_peak_a=peak, limit_at_25c_only_a=0.9)
            assert peak < 0.9
    # A single 22 V negative converter would have to carry both loads.
    hi = result["N19"]["raw_magnitude_v"][1]
    load = result["N19"]["estimated_raw_current_a"] + result["N12"]["estimated_raw_current_a"]
    result["combined_negative_trial_peak_a"] = load * (1 + hi / (9.8 * 0.75)) + 9.8 * (hi + 1) / (
        9.8 + hi + 1
    ) / (68e-6 * 0.8 * 1e6)
    return result
