"""Independent startup, overload and stored-charge bounds for C45 and C44."""

import itertools
import json
import math

import numpy as np
from c37_shop import table
from c37_transfer import corners, span
from c45.screen import MEASURES
from c45_design import BASE, POWER, ROOT
from c45_fault import FAST, HIGH, LOW, RUN, SLOW


def population():
    a, w = (
        {p["ref"]: p for p in json.loads((folder / "components.json").read_text())}
        for folder in (BASE / "c44/audio", POWER)
    )

    def check(board, ref, part, nets):
        assert board[ref]["part"].startswith(part), ref
        assert [p["net"] for p in board[ref]["pins"]] == nets.split(), ref

    for ref, part, nets in [
        ("R39", "0.040R 1%", "LIMITED5 INSERT5"),
        ("R40", "365k 1%", "I_MON I_AVG"),
        ("R41", "12.6k 0.1%", "REF25 I_TRIP"),
        ("R42", "8.45k 0.1%", "I_TRIP GND"),
        ("C38", "100nF X7R 25V", "I_AVG GND"),
        ("U16", "INA190A4IDCKR", "GND GND PROTECTED LIMITED5 INSERT5 I_MON"),
        ("U17", "TLV9021DCKR", "BAD_N GND I_TRIP I_AVG PROTECTED"),
    ]:
        check(w, ref, part, nets)
    assert {"U28", "K2", "R540"}.isdisjoint(a)
    assert a["K1"]["part"] == "G5V-2-H1 DC5" and a["K3"]["part"] == "IM21GR"
    for ref, part, nets in [
        ("R541", "82 1% 0.75W", "K3_RETURN GAIN_LOW"),
        ("R500", "9.1k 0.1%", "+5V VREF_2V5"),
        ("R60", "2.67k 0.1%", "VREF_2V5 REF_SENSE"),
        ("R501", "7.32k 0.1%", "REF_SENSE GND"),
        ("R57", "4.99k 0.1%", "+5V SENSE5"),
        ("R58", "3.01k 0.1%", "SENSE5 GND"),
        ("C500", "100uF", "+5V GND"),
        ("C502", "100uF", "VREF_2V5 GND"),
        ("C503", "100nF", "VREF_2V5 GND"),
    ]:
        check(a, ref, part, nets)
    caps = {
        ref: r["part"].split()[0]
        for ref, r in a.items()
        if ref.startswith("C") and any(p["net"] in {"VIN5", "FUSED5", "+5V"} for p in r["pins"])
    }
    assert caps == dict(C500="100uF", C501="100nF", C30="100nF", C504="4.7uF")


def decay(save):
    # Open U39. High-impedance sense inputs. No relay, leakage or other loads.
    # Both voltages start at equilibrium with the 5 V node forced to 5.25 V.
    rows = []
    for signs in itertools.product((-1, 1), repeat=7):
        r57, r58, r500, r60, r501 = [
            r * (1 + 0.002 * s) for r, s in zip((4990, 3010, 9100, 2670, 7320), signs[:5], strict=True)
        ]
        c, d = [
            (100e-6 * (1 + 0.2 * s) + b * 1e-6 * (1 + 0.1 * s))
            for s, b in zip(signs[5:], (0.2, 0.1), strict=True)
        ]
        g = 1 / r500
        a = np.array([[-(g + 1 / (r57 + r58)) / c, g / c], [g / d, -(g + 1 / (r60 + r501)) / d]])
        start = np.array([5.25, 5.25 * (r60 + r501) / (r500 + r60 + r501)])
        poles, vectors = np.linalg.eig(a)
        weights = np.linalg.solve(vectors, start)
        assert np.max(poles) < 0 and np.allclose(
            a @ start, [-5.25 / (r57 + r58) / c - (5.25 - start[1]) * g / c, 0]
        )

        def state(t):
            return vectors @ (weights * np.exp(poles * t))

        def crossing(i, target):
            lo, hi = 0.0, 10.0
            assert state(lo)[i] > target > state(hi)[i]
            for _ in range(40):
                m = (lo + hi) / 2
                if state(m)[i] > target:
                    lo = m
                else:
                    hi = m
            return hi

        rows.append(
            dict(
                corner="".join("+" if x > 0 else "-" for x in signs),
                rail_80ms_V=round(state(0.08)[0], 6),
                ref_80ms_V=round(state(0.08)[1], 6),
                rail_1s_V=round(state(1)[0], 6),
                ref_1s_V=round(state(1)[1], 6),
                rail_to_100mV_s=round(crossing(0, 0.1), 6),
                ref_to_100mV_s=round(crossing(1, 0.1), 6),
                sense5_short_uA=round(5.25 / r57 * 1e6, 3),
                ref_sense_short_uA=round(start[1] / r60 * 1e6, 3),
            )
        )
    table(ROOT / "decay.csv", rows, save)
    return {k: max(r[k] for r in rows) for k in rows[0] if k != "corner"}


def check(save):
    population()
    trip = span(corners(12600, 8450))
    assert LOW < trip[0] < trip[1] < HIGH
    assert MEASURES["trip_mA"] == (LOW, HIGH) and MEASURES["running_mA"][1] == RUN
    assert MEASURES["tau_ms"] == (FAST, SLOW) and FAST < 365 * 0.985 * 0.09 < 365 * 1.015 * 0.11 < SLOW
    # C39 winding assumptions, upper supply, low coil resistance and cold copper.
    k1 = 5250 / (166.7 * 0.9 * 0.908)
    k3 = 5250 / (180 * 0.9 * 0.908 + 82 * 0.98)
    estimate = 25.5 + k1 + k3
    short = 5250 / (82 * 0.98)
    assert estimate < RUN and estimate + short - k3 < HIGH
    catalogue = 120 + 5.17 + 0.22
    assert catalogue < 130
    baseline = RUN + 0.03
    charge = 130 * 5.17
    full_limit = (130 + 0.12) * 5.17 / (362 - baseline)
    single = baseline + charge / FAST
    assert full_limit < 3 and single < LOW
    # Account for accumulation. All charge concentrated at the end of
    # each interval overbounds the response of a nonnegative RC kernel.
    spacing = -SLOW * math.log1p(-charge / FAST / (LOW - baseline))
    stress = baseline + (456 - baseline) * -math.expm1(-3 / FAST)
    assert stress > LOW
    path = 1 / 3 + 0.135 + 0.055 + 0.5 + 0.02
    bound = 4750 * (-math.expm1(-150 / SLOW)) / HIGH - path
    assert 34 < bound < 35
    fault39 = 4.75 / (39 + path)
    fault40 = 4.75 / (40 + path)
    assert 1000 * fault40 < LOW < 1000 * fault39 < trip[0]
    return dict(
        trip_mA=trip,
        nominal_mA=round(312.5 * 8450 / 21050, 4),
        divider_max_uA=round(2.5 * 1.0025 / 21050 / 0.998 * 1e6, 4),
        coil_max_mA=dict(K1=round(k1, 4), K3=round(k3, 4)),
        calculated_running_mA=round(estimate, 4),
        allocated_mA=RUN,
        k3_short_max_mA=round(estimate + short - k3, 4),
        ballast_short_max_mW=round(5.25 * short, 4),
        maximum_catalogue_uF=catalogue,
        charge_uC=charge,
        full_limit_ms=round(full_limit, 5),
        isolated_charge_bound_mA=round(single, 4),
        charge_spacing_bound_ms=round(spacing, 4),
        three_ms_peak_mA=round(stress, 4),
        remote_150ms_ohm=round(bound, 4),
        remote_39_mA=round(fault39 * 1000, 5),
        remote_40_W=round(fault40**2 * 40, 5),
        passive_decay=decay(save),
    )
