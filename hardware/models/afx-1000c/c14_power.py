"""Design calculations. No measured performance or guaranteed timing implied."""

import itertools
import math

from hardware.electronics.common.netlists import number


def filter_model(r6, r7, cap, frequency, scale, esr):
    # Conducting D24. Same incremental diode and cable impedance in both cases.
    s = 2j * math.pi * frequency
    ya = 1 / 10000 + 1 / (esr + 1 / (s * 220e-6 * scale))
    yb = 1 / (esr + 1 / (s * cap * scale))
    za = r6 / (1 + r6 * ya)
    path = za + r7 + 0.6
    divider = 1 / (1 + path * yb)
    return 20 * math.log10(abs(divider / (1 + r6 * ya))), abs(path * divider)


def power(boards):
    def values(name, refs):
        return [number(boards[name][r].findtext("value")) for r in refs.split()]

    r6, r7, bleed, c8, r10, c11, r14, r9 = values("power", "R6 R7 R12 C8 R10 C11 R14 R9")
    c54, top, bottom, sense, ground, direct = values("insert", "C54 R51 R52 R53 R54 R59")
    assert (r6, r7, bleed, r10, r14, r9) == (8.2, 6.8, 10000, 75000, 2200, 10000)
    assert all(math.isclose(a, b) for a, b in zip([c8, c54, c11], [220e-6, 100e-6, 4.7e-6]))
    assert (top, bottom, sense, ground, direct) == (4700, 4700, 604000, 10000, 845000)

    def rounded(**d):
        return {k: round(v, 6) for k, v in d.items()}

    high = 1.01 * 1.005
    low = 0.99 * 0.995
    ib = 24.96 / (bleed * low)

    def trough(ma, vf=0.44, a=r6, b=r7):
        return 23.04 - vf - 0.05 - high * a * ib - (high * (a + b) + 0.50) * ma / 1000

    assert trough(26) > 22.1 and trough(28) < 22.1 and trough(34) < 22
    assert trough(26, 0.60) < 22 and trough(26, 0.44, 10, 10) < 22
    # Stereo peak current example with both outputs sourcing simultaneously.
    # Quiescent maximum plus divider, two 10k loads/channel, feedback and 100 pF cable.
    peak = 24.96 / 2
    load = 2 * peak * (1 / 9900 + 1 / 10000 + 1 / (18250 * 0.999) + 2 * math.pi * 20000 * (15 + 100) * 1e-12)
    dc = 0.010 + 24.96 / (top + bottom) / 0.999 + peak / sense / 0.999 + 24.96 / direct / 0.999 + load
    rail = rounded(
        c13_26mA_V=trough(26, 0.44, 10, 10),
        at_20mA_V=trough(20),
        at_25mA_V=trough(25),
        at_26mA_V=trough(26),
        at_28mA_V=trough(28),
        at_34mA_V=trough(34),
        at_26mA_600mV_V=trough(26, 0.6),
        load_example_mA=dc * 1000,
        max_current_for_22V1_mA=(trough(0) - 22.1) / (high * (r6 + r7) + 0.5) * 1000,
    )
    i24 = 0.026 + ib
    i5 = 1.5 + 24.96 * i24 / (0.7 * 4.75)
    # At assertion, C11 holds its pre-fault voltage. R9 conducts both leakage currents.
    # Use +/-1 uA HC input, 1 uA FAULT leakage, ideal stable 4.75 V source.
    fast = r10 * 0.99
    slow = r10 * 1.01
    start = 4.75 - 1e-6 * (2 * r9 * 1.01 + slow + 1.01 * r14)
    floor = 0.18 + 1e-6 * (slow + r14 * 1.01)
    early = fast * 3.8e-6 * math.log((start + fast * 1e-6) / (0.55 * 4.75 + fast * 1e-6 + r14 * 1.01e-6))
    late = (
        slow * c11 * 1.10 * math.log((4.75 + 1e-6 * (slow + r9 * 1.01 + r14 * 1.01) - floor) / (0.95 - floor))
        + 0.011
    )
    e8, e54 = (0.5 * c * 1.2 * 24.96**2 for c in (c8, c54))
    charge = (e8 + e54) / (0.475 * 4.75 * 0.7 - 24.96 * i24)
    assert charge < early < late and i5 < 3334 / 1430
    timing = rounded(
        assumed_input_A=i5,
        remaining_path_ohms_at_45mOhm_U1=0.35 / i5 - 0.045,
        filter_min_screen_s=early,
        adverse_fault_screen_s=late,
        ideal_charge_s=charge,
        derated_65pct_early_s=early * 0.65 * c11 / 3.8e-6,
        C8_energy_J=e8,
        C54_energy_J=e54,
        R7_initial_W=24.96**2 / (r7 * low),
        R7_equivalent_ms=1000 * e8 * r7 * low / 24.96**2,
    )
    response = {}
    for freq in [20, 100, 1000, 20000, 100000]:

        def compare(scale, esr):
            old, z1 = filter_model(10, 10, 47e-6, freq, scale, esr)
            new, z2 = filter_model(r6, r7, c54, freq, scale, esr)
            return rounded(c13_dB=old, c14_dB=new, change_dB=new - old, c13_ohm=z1, c14_ohm=z2)

        response[str(freq)] = compare(1, 0)
        assert response[str(freq)]["change_dB"] < 0
        cases = [compare(s, e) for s, e in itertools.product((0.8, 1, 1.2), (0, 0.1, 0.35))]
        response[str(freq)]["worst_paired_change_dB"] = max(r["change_dB"] for r in cases)
    return {
        **timing,
        "line_rail": rail,
        "small_signal_Hz": response,
        "supervisor": supervisor(trough(26), top, bottom, sense, ground, direct, c54),
    }


def supervisor(low, top, bottom, sense, ground, direct, cap):
    # Sweep full comparator limits and assumed +/-0.2% resistor errors including drift.
    # The VMID divider is loaded by R53. Solve both nodes, including SENSE current.
    corners = []
    for offsets in itertools.product((0.998, 1.002), repeat=5):
        a, b, m, g, d = [
            1 / (r * t) for r, t in zip((top, bottom, sense, ground, direct), offsets, strict=True)
        ]
        for current in [-25e-9, 25e-9]:
            divisor = d + m + g
            vm_den = a + b + m

            def trip(level):
                return (level * (divisor - m * m / vm_den) + current) / (d + m * a / vm_den)

            falling = 0.405 * 0.98
            start = trip(0.405 * 1.02 * 1.03)
            trip_vm = (falling * divisor + current - d * 24.96) / m
            # Assume the highest prior VMID is frozen after disconnection.
            # Find the earliest loss of nominal MAIN positive swing under that assumption.
            vm = (24.96 * (a + m * d / divisor) - m * current / divisor) / (vm_den - m * m / divisor)
            last_trip = (falling * divisor + current - m * vm) / d
            clip = vm + 0.25 + math.sqrt(2) * 1.228 * 1.02
            window = (last_trip - clip) * cap * 0.8 / 0.026
            corners.append((start, trip(falling), trip_vm, vm, last_trip, window))
    release = max(c[0] for c in corners)
    window = min(c[-1] for c in corners)
    assert release < low and window > 0.007

    # Nominal isolated loss, logic remains on. Integrate until useful positive swing is lost.
    def loss(r53, r59):
        v = low
        a, b, m, g, d = (1 / r for r in (top, bottom, r53, ground, r59))
        vm = v * (a + m * d / (m + g + d)) / (a + b + m - m * m / (m + g + d))
        trip_ms = None
        for step in range(20000):
            s = (m * vm + d * v) / (d + m + g)
            if s < 0.405 and trip_ms is None:
                trip_ms = round(step * 0.01, 2)
            if v - vm < 0.25 + 1.228 * math.sqrt(2) * 1.02:
                return dict(trip_ms=trip_ms, nominal_MAIN_swing_limit_ms=round(step * 0.01, 2))
            feed = (v - vm) * a
            v -= 1e-5 * (0.0237 + feed + (v - s) * d) / cap
            vm += 1e-5 * (feed - vm * b - (vm - s) * m) / 100e-6
        raise AssertionError("expected loss of headroom")

    previous = loss(240000, math.inf)
    new = loss(sense, direct)
    assert previous["trip_ms"] is None and new["trip_ms"] + 7 < new["nominal_MAIN_swing_limit_ms"]
    return dict(
        corners=len(corners),
        max_rising_V=round(release, 6),
        min_falling_V=round(min(x[1] for x in corners), 6),
        min_VMID_trip_at_24V96_V=round(min(x[2] for x in corners), 6),
        max_prefault_VMID_V=round(max(x[3] for x in corners), 6),
        min_trip_frozen_VMID_V=round(min(x[4] for x in corners), 6),
        min_MAIN_window_ms=round(1000 * window, 4),
        midpoint_only_same_reservoir=previous,
        c14=new,
    )
