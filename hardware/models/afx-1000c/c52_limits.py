"""C52 installed divider and normal insert charge. Units V, mA, ms, µF and µC."""

import csv
import json
import math

import c46_dc as dc
import c48_source
import c51_ports
from c37_shop import table
from c37_transfer import corners, span
from c45_fault import FAST, SLOW
from c52_fault import ROOT, TRIP


def population():
    audio = json.loads((ROOT.parent / "c47/audio/components.json").read_text())
    supply = {p["ref"] for p in audio if any(x["net"] in ("FUSED5", "+5V", "VIN5") for x in p["pins"])}
    assert supply == set("J_PWR1 F1 C500 C501 R500 K1 U27 C30 K3 D2 R57 R60 U39 C504 R542".split())
    parts = {p["ref"]: p for p in audio}
    for ref, nets in [("R500", "+5V GND"), ("R57", "+5V SENSE5"), ("R58", "SENSE5 GND"), ("C500", "+5V GND")]:
        assert [p["net"] for p in parts[ref]["pins"]] == nets.split()
    with (ROOT / "estimate.csv").open() as f:
        paid = {key: r["order"] for r in csv.DictReader(f) for key in r["placements"].split()}
    for ref, mpn in [
        ("A.C500", "35YXF47MEFC6.3X11"),
        ("A.R500", "RT0603BRD072K67L"),
        ("A.R57", "TD03G4991BT"),
        ("A.R58", "RT0603BRD073K01L"),
        ("W.R41", "RT0603BRD0712K6L"),
        ("W.R42", "RT0603BRD076K19L"),
    ]:
        assert paid[ref] == mpn, (ref, paid[ref])
    values = {p["ref"]: p["part"] for p in json.loads((ROOT / "power/components.json").read_text())}
    chips = {ref: val for ref, val in values.items() if ref.startswith("U")}
    assert set(chips) == {f"U{i}" for i in range(1, 18)}
    for ref, val in chips.items():
        assert val == paid["W." + ref], (ref, val, paid["W." + ref])
    assert [values[k] for k in ["R39", "R40", "R41", "R42"]] == [
        "0.040R 1%",
        "365k 1%",
        "12.6k 0.1%",
        "6.19k 0.1%",
    ]


def normal():
    population()
    thresholds = list(corners(12600, 6190))
    assert len(thresholds) == 128 and TRIP[0] < min(thresholds) < max(thresholds) < TRIP[1]
    # Assign full entry divider, bleed, leakage and non-passive budgets.
    # Credit only R500 and R57+R58, with 2 µA input draw included in fixed.
    g = (1 / 2.67 + 1 / 8) / 0.998
    fixed = dc.K1_MAX + dc.K3_MAX + dc.OTHER + 0.03 - g * 5.25
    assert dc.OTHER == 25.5 and fixed > dc.K1_MAX + dc.K3_MAX + dc.ENTRY + dc.DIV
    cmin = 47 * 0.8
    qmax = 65 * 5.25
    assert 47 * 1.2 + 5.17 + 0.22 < 65
    # I <= fixed + g*(Q/Cmin + allowance) + dQ/dt.
    # F'(y) in [FAST,SLOW], dF/dt = I-y. F(y)-Q <= F(base) is invariant.
    allowance = 0.25
    base = fixed + g * allowance
    assert g / cmin < 1 / SLOW
    bound = base + qmax / FAST
    assert 95.03 < TRIP[0] and bound < TRIP[0]
    # Preserve original continuous limiting screen independently.
    limit_ms = (65 + 0.12) * 5.17 / (230 - 95.03)
    assert limit_ms < 3
    return dict(
        transfer_mA=span(thresholds),
        screen_mA=list(TRIP),
        fixed_mA=round(fixed, 5),
        conductance_mA_per_V=round(g, 6),
        min_charge_slope_uF=cmin,
        max_charge_uC=qmax,
        headroom_for_voltage_error_V=allowance,
        base_mA=round(base, 5),
        peak_bound_mA=round(bound, 5),
        margin_mA=round(TRIP[0] - bound, 5),
        continuous_limit_ms=round(limit_ms, 5),
    )


def copper(save):
    # c52_build verifies identical board bytes except the R42 and U5 values. Use the same matrices.
    data = dc.circuits(ROOT.parent / "c51", c51_ports)
    data["P"], _ = c48_source.panel_network()
    current = 2.5 * 1.0025 / (0.998 * (12600 + 6190))
    assert 0.000133 < current < 0.000135
    data["W"].update(reference_A=0.000381, divider_A=0.000135, divider_fraction=6190 / 18790)
    sweep = c48_source.overlap(data, (230, 305))
    table(ROOT / "overlap.csv", sweep, save)
    return sweep[-1]


def cycles():
    """Exercise the bound using exact linear-ramp convolution, and a counterexample."""
    import itertools

    model = normal()
    fields = {}
    for tau, cap, rise, fall, hold in itertools.product(
        [FAST, 36.5, SLOW], [37.6, 47, 65], [1.65, 2.5, 7], [5, 15, 90], [0, 35, 200]
    ):
        # Artificial bounded load. C in uF. The load remains high even near 0 V.
        # Discharging subtracts from the feed, recharging adds the same charge.
        state = 0
        highest = 0
        for _ in range(20):
            for start, end, dt in [(0, 5.25, rise), (5.25, 5.25, hold), (5.25, 0, fall)]:
                if not dt:
                    continue
                slope = (end - start) / dt
                a = model["fixed_mA"] + model["conductance_mA_per_V"] * start + cap * slope
                b = model["conductance_mA_per_V"] * slope
                assert 0 <= min(a, a + b * dt) and max(a, a + b * dt) < 305

                def y(t):
                    return a + b * (t - tau) + (state - a + b * tau) * math.exp(-t / tau)

                # Check both ends and the one possible interior stationary point.
                ratio = (state - a + b * tau) / (b * tau) if b else 0
                times = [0, dt]
                if ratio > 1:
                    turning = tau * math.log(ratio)
                    if turning < dt:
                        times.append(turning)
                for t in times:
                    value = y(t)
                    assert value <= model["base_mA"] + cap * (start + slope * t) / tau + 1e-4
                    highest = max(value, highest)
                state = y(dt)
        fields[tau, cap, rise, fall, hold] = highest
    # C49 allowed surplus above 95.03 mA, without requiring a preceding reduction.
    # Show why transplanting the old screen to C52 would admit a nuisance trip.
    prior = 95.03
    pulse = 300
    width = 1.6
    assert (pulse - prior) * width < 336.05 and width < 3
    old = prior + (pulse - prior) * (-math.expm1(-width / FAST))
    assert TRIP[0] < old < 118.5 and max(fields.values()) < model["peak_bound_mA"]
    return dict(
        trials=len(fields),
        cycles_per_trial=20,
        peak_mA=round(max(fields.values()), 4),
        old_screen_example_mA=round(old, 4),
    )
