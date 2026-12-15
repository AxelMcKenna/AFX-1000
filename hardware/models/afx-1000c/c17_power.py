"""C17 independent bias, logic-loss and regulator current bounds from the netlist."""

import itertools
import math

import c16_power

from hardware.electronics.common.netlists import number


def update(power, parts):
    def v(ref):
        return number(parts[ref].findtext("value"))

    # Passing the C16 report into update would count the 5 V change twice.
    c16_power.update(power, parts, window=True)
    checks = power["supervisor"]
    # A real fault can drive one input while the other remains charged.
    # Solve the two-input divider independently of the equal-input screen.
    sense = []
    for a, b, c, i in itertools.product((0.998, 1.002), (0.998, 1.002), (0.998, 1.002), (-25e-9, 25e-9)):
        m, h, g = v("R53") * a, v("R71") * b, v("R63") * c
        ref = checks["U36"]

        def node(mid, shunt):
            return (mid / m + shunt / h - i) / (1 / m + 1 / h + 1 / g)

        sense.append(
            (
                node(ref["min_VMID_V"], ref["min_shunt_V"]),
                node(ref["max_VMID_V"], ref["max_shunt_V"]),
                node(ref["max_VMID_V"], 0.01),
                node(0, ref["max_shunt_V"]),
            )
        )
    assert min(r[0] for r in sense) > 0.404 and max(r[1] for r in sense) < 0.50
    assert max(max(r[2:]) for r in sense) < 0.387
    checks["U34"]["MID_SENSE"] = dict(
        zip(
            ("min_normal_V", "max_normal_V", "max_shunt_short_V", "max_VMID_short_V"),
            [round(f(r[n] for r in sense), 6) for n, f in enumerate((min, max, max, max))],
            strict=True,
        )
    )
    watts = 24.96**2 / (v("R51") * 0.998)
    assert watts < 0.075
    checks["U36"]["max_fault_W_each_R51_R72"] = round(watts, 6)
    for key in ["max_R51_W", "max_R51_mA"]:
        checks["U36"][key.replace("R51", "combined_R51_R72")] = checks["U36"].pop(key)
    over = []
    for a, b, i in itertools.product((0.998, 1.002), (0.998, 1.002), (-15e-9, 15e-9)):
        top, bottom = v("R65") * a, v("R66") * b
        over.append(tuple(x * (1 + top / bottom) + top * i for x in (0.387, 0.396, 0.404)))
    max_ref = checks["U36"]["max_shunt_V"]
    ov = dict(
        min_OV_release_V=min(r[0] for r in over),
        min_OV_trip_V=min(r[1] for r in over),
        max_OV_trip_V=max(r[2] for r in over),
        min_release_margin_V=min(r[0] for r in over) - max_ref,
    )
    assert ov["min_release_margin_V"] > 0.1 and ov["max_OV_trip_V"] < 13
    checks["U34"].update(
        {
            "SHUNT": {k: round(x, 6) for k, x in ov.items()},
            "VMID_input_limit_nA": 25,
            "SHUNT_input_limit_nA": 15,
        }
    )

    # Hold the worst local sink constant even after 3V3 falls to zero.
    # Includes MR current, leakage and both supervisors. Qualify 100 uA.
    sink = 100e-6
    g33_low = 3.07 * 0.985
    g33_high = 3.07 * 1.015 * 1.025
    supply = []
    for scale, cap in itertools.product((0.998, 1.002), (4e-6, 12e-6)):
        r = v("R67") * scale
        # Conservative lower bound after a monotonic loss from steady state.
        # CT_LINE must be discharged before TIMER_VDD reaches 1.8 V.
        head = g33_low - r * sink
        hold = r * cap * math.log(g33_low / (1.8 + r * sink))
        rise = -r * (cap + v("C58") * 1.2) * math.log(1 - 1.8 / (3.2 - r * sink))
        supply.append((head, hold, rise))
    start = min(r[0] for r in supply)
    ms = min(r[1] for r in supply) * 1000
    ready = max(r[2] for r in supply) * 1000 + 28
    assert ms > 3.5 and ready < 100 and start > 2.7 and g33_high < 3.2
    # Require measured combined assertion and discharge within 2 ms.
    checks["U37"] = dict(
        min_trip_V=round(g33_low, 6),
        max_release_V=round(g33_high, 6),
        min_steady_timer_at_trip_V=round(start, 6),
        max_held_sink_uA=100,
        C57_effective_uF=[4, 12],
        min_time_to_1V8_ms=round(ms, 6),
        max_start_to_1V8_plus_open_CT_ms=round(ready, 6),
        required_reset_and_discharge_ms=2,
        remaining_time_ms=round(ms - 2, 6),
    )
    power["assumed_input_A"] = round(power["assumed_input_A"] + 0.00015, 6)
    power["remaining_path_ohms_at_45mOhm_U1"] = round(0.35 / power["assumed_input_A"] - 0.045, 6)


def bias_filter(parts):
    def v(ref):
        return number(parts[ref].findtext("value"))

    # Thevenin impedance at the bias input. Integrate 4 k T Re(Z)
    # over audio bandwidth. Ignore the external load for the noise estimate.
    a, b, c = [v(ref) * 1.002 for ref in ("R68", "R69", "R70")]
    ca, cb = [v(ref) * 0.90 for ref in ("C59", "C60")]

    def spectral(f):
        s = 2j * math.pi * f
        z1 = 1 / (1 / a + s * ca)
        z2 = 1 / (1 / (z1 + b) + s * cb)
        return 4 * 1.380649e-23 * 323.15 * (z2.real + c)

    def noise(n):
        df = (20000 - 20) / n
        return math.sqrt(df * sum(spectral(20 + (j + 0.5) * df) for j in range(n)))

    en = noise(65536)
    assert abs(en / noise(32768) - 1) < 1e-5
    gain = 1 + v("R416") * 1.002 / (v("R415") * 0.998 + 100)
    reference = 1 / abs(
        1 + 2j * math.pi * 20 * (a * ca + (a + b) * cb) - (2 * math.pi * 20) ** 2 * a * b * ca * cb
    )
    # Allow a 10 nA sink or source per node including contamination,
    # capacitor leakage and both inputs. Verify real drift separately.
    drift = 10e-9 * (2 * a + b + c)
    # Limiter current only, assuming a 0 V input clamp and a charged filter.
    current = 12.943 / (v("R70") * 0.998)
    assert current < 0.010 and en * gain < 7e-6 and drift < 0.025
    return dict(
        T_C=50,
        section_s=[round(a * ca, 6), round(b * cb, 6)],
        VMID_transfer_at_20Hz_dB=round(20 * math.log10(reference), 4),
        input_uVrms=round(en * 1e6, 5),
        MAIN_output_uVrms=round(en * gain * 1e6, 5),
        DC_error_at_10nA_each_V=round(drift, 6),
        R70_at_12V943_mA=round(current * 1000, 4),
    )
