"""ADP5071 Rev E pp. 3–7, 18–21. Conditional DC and CCM screens, SI units."""

from itertools import product
from math import pi

from hardware.electronics.power_distribution.p03.analysis import buck_interval, guard_limit


def raw_pair(r, rails):
    ss = [0.0384 - 1.28e-7 * r("R49") * k for k in (1.02, 0.98)]
    assert 50e3 <= r("R49") * 0.98 and r("R49") * 1.02 <= 268e3
    # Both EN inputs share a divider. 1.48 Mohm pulldown per pin is typical.
    enable = [
        v * (1 + r("R44") * a * (1 / (r("R45") * b) + 2 / 1.48e6))
        for v, a, b in product((1.125, 1.175), (0.997, 1.003), (0.997, 1.003))
    ]
    assert max(enable) < rails["DIG"]["source_magnitude_v"][0]
    results = dict(soft_start_s=ss, enable_typical_pulldown_v=[min(enable), max(enable)])
    for side, top, base, drop, ind, comp, cc in [
        ("P", "R1", "R3", "R8", "L1", "R6", "C13"),
        ("N", "R5", "R4", "R9", "L2", "R7", "C15"),
    ]:
        neg = side == "N"
        raw = []
        for a, b, e, h, i in product((-1, 1), repeat=5):
            rt = r(top) * (1 + 0.0025 * a)
            rb = r(base) * (1 + 0.0025 * b)
            fb = 0.8 * (1 + 0.015 * e)
            # Negative output magnitude = (VREF-FB2)*(1+Rt/Rb)-VREF.
            raw.append(fb * (1 + rt / rb) + i * 100e-9 * rt - (1.6 * (1 + 0.015 * h) if neg else 0))
        # Extra ripple, line/load and trace allocation per raw rail.
        low, high = min(raw) - 0.1, max(raw) + 0.1
        loads = []
        for suffix, bleed in (("19", "R38" if neg else "R24"), ("12", "R43" if neg else "R29")):
            vmin, vmax = rails[side + suffix]["source_magnitude_v"]
            upper = suffix == "19"
            # C04 per-rail auxiliary current assumptions retained.
            amps = (0.026 if upper else 0.151) + vmax / (0.97 * r(bleed)) + 0.0034
            amps += (0.0225 if neg else 0) + (0.003 if upper else 0)
            loads.append(amps)
            series = 0 if upper else r(drop)
            head = low - vmax - amps * series * 1.03 - (0.45 if neg else 2.0)
            assert head > 0, (side, suffix, head)
            dissip = amps**2 * series * 1.03
            assert dissip < 2
            # Allow all allocated current to return through ground or the load.
            # Upper bound includes quiescent current dissipating the entire supply.
            external = 0.025 if upper else 0.150
            ldo = high * amps - 0.97 * series * amps**2 - vmin * external
            results[side + suffix] = dict(
                raw_load_a=amps,
                remaining_dropout_margin_v=head,
                resistor_w=dissip,
                full_load_thermal_allowance_w=ldo,
                required_c_per_w_at_55c_for_125c=70 / ldo,
            )
        load = sum(loads) + high / (r(top) * 0.9975)
        # Estimate the load at the limit of the combined steady output allocation.
        # Add conversion loss to average current. Use full specified frequency limits.
        # Illustrative simultaneous linear rise of local bulk only. Remote
        # capacitance and the timing of the SET servos require a dynamic test.
        bulk, post = ("C8 C9 C51 C56", "C52 C57") if neg else ("C5 C6 C36 C41", "C37 C42")
        charge = high * sum(r(ref) for ref in bulk.split())
        charge += sum(
            r(ref) * rails[side + rail]["source_magnitude_v"][1]
            for ref, rail in zip(post.split(), ("19", "12"), strict=True)
        )
        ramp = 1.2 * charge / min(ss)
        start_full = []
        start_isolated = []
        peaks = []
        stresses = []
        rhp = []
        fc = []
        min_l = []
        timings = []
        for vi, vo, l, f, vd in product(
            (9.8, 13.2), (low, high), (0.8 * r(ind), 1.2 * r(ind)), (1.13e6, 1.27e6), (0.3, 1.0)
        ):
            d = (vo + vd) / (vi + vo + vd) if neg else 1 - vi / (vo + vd)
            peak = load * (vo / (vi * 0.75) + int(neg)) + vi * d / (2 * l * f)
            peaks.append(peak)
            ratio = vo / (vi * 0.75) + int(neg)
            start_full.append(peak + ramp * ratio)
            start_isolated.append(peak + (ramp - 0.025 - 0.15) * ratio)
            stresses.append(vo + vd + (vi if neg else 0))
            min_l.append(vi * (0.13 / (1 - d) - 0.16) * 1e-6)
            timings.append(min(d, 1 - d) / f)
            rhp.append(vo / load * (1 - d) ** 2 / (2 * pi * l * (d if neg else 1)))
            for cout, gm in product((21e-6, 50e-6), (0.00027, 0.00033)):
                denom = vo * (vi + 2 * vo if neg else vo)
                fc.append(0.8 * vi * gm * 12.5 * r(comp) / (2 * pi * cout * denom))
        limit = 1.2 if neg else 2
        assert min(timings) > 60e-9 and max(min_l) < r(ind) * 0.8
        assert max(peaks) < limit and max(stresses) < 39
        assert max(fc) < min(rhp) / 10
        assert max(start_isolated) < limit
        results[side] = dict(
            ramp_local_charge_a=ramp,
            ramp_with_full_load_peak_a=max(start_full),
            full_load_ramp_within_limit=max(start_full) < limit,
            ramp_isolated_peak_a=max(start_isolated),
            raw_v=[low, high],
            total_load_a=load,
            peak_switch_a=max(peaks),
            current_limit_min_a=limit,
            remaining_spike_budget_v=39 - max(stresses),
            peak_switch_v_without_spikes=max(stresses),
            min_inductance_h=max(min_l),
            min_rhp_zero_hz=min(rhp),
            estimated_crossover_hz=[min(fc), max(fc)],
            comp_zero_hz=1 / (2 * pi * r(comp) * r(cc)),
            corners=len(peaks),
        )
    # Keep the two 5 V branches separate and account for downstream LDO losses.
    bipolar = sum(results[s]["raw_v"][1] * results[s]["total_load_a"] for s in ("P", "N"))
    results["bipolar_raw_w"] = bipolar
    # Worst-case ledger, deliberately separate from the per-switch calculation.
    limit = guard_limit(r("R107"))["current_interval_a"]
    results["guard_current_a"] = limit
    prereg = buck_interval(r("R220"), r("R221"))[1] + 0.05
    results["input"] = {}
    for digital in (1.574, 1.8, 2.4):
        watts = (
            bipolar / 0.75
            + (rails["DIG"]["source_magnitude_v"][1] * (digital + 0.024) + prereg * 0.259) / 0.85
            + 13.2 * 0.03
        )
        amps = watts / 9.8 + 0.09
        assert amps < 4.0 < limit[0]
        results["input"][str(digital)] = dict(
            protected_bus_w=watts,
            aux_a=0.09,
            at_9v8_a=amps,
            at_12v_a=watts / 12 + 0.09,
            guard_margin_at_9v8_before_inrush_a=limit[0] - amps,
        )
    return results
