"""Check the physical D28 path and C31 gate, coil and shutdown budgets."""

import itertools
import json
import math

from c31_build import BASE, NEW, PREV, rows

from hardware.electronics.common.netlists import number


def check(parts, pins, *, filtered=False, buffered=False, h1=False):
    def value(ref):
        return number(parts[ref].findtext("value"))

    def nets(ref, names):
        assert len(pins[ref]) == len(names.split())
        for i, n in enumerate(names.split(), 1):
            actual = pins[ref][str(i)]
            assert actual.startswith("unconnected-") if n == "-" else actual == n, (ref, i, actual)

    assert parts["U35"].findtext("value") == NEW
    assert parts["U35"].findtext("footprint") == "Package_TO_SOT_SMD:SOT-23-5"
    nets("U35", "- RELAY_PERMISSION GND CONTACTS_DRIVE +3V3")
    nets("U27", "RELAY_GATE GND +5V - +3V3 +5V")
    nets("U26", "PG_OK GND MANUAL_N CT_5V SENSE5 +3V3")
    nets(
        "U24",
        "CLEAR_N +3V3 HEARTBEAT +3V3 HEARTBEAT_SEEN - GND - RELAY_PERMISSION +3V3 HEARTBEAT HEARTBEAT_SEEN CLEAR_N +3V3",
    )
    nets("R29", "RELAY_PERMISSION GND")
    nets("R30", "CONTACTS_DRIVE RELAY_GATE")
    nets("R31", "RELAY_GATE GND")
    nets("R57", "+5V SENSE5")
    nets("R58", "SENSE5 GND")
    nets("Q1", "RELAY_GATE GND COIL_LOW")
    feedback = "D28" if buffered else "RELAY_PERMISSION"
    nets("J_BP2", f"HEARTBEAT DSP_READY {feedback} SEND +3V3 GND")
    assert {(r, n) for r in parts for n, v in pins[r].items() if v == "RELAY_PERMISSION"} == {
        ("U24", "9"),
        ("R29", "1"),
        ("U35", "2"),
        ("U38", "2") if buffered else ("J_BP2", "3"),
    }
    panel = json.loads((BASE / "c21/controller/components.json").read_text())
    assert {(p["ref"], pin["number"]) for p in panel for pin in p["pins"] if pin["net"] == "D28"} == {
        ("J6", "3"),
        ("A1", "35"),
    }
    (wire,) = [w for w in rows(PREV / "wires.csv") if w["signal"] == "D28"]
    assert [wire[k] for k in ("from", "pin", "to", "target_pin")] == ["P.J6", "3", "A.J_BP2", "3"]
    firmware = BASE.parents[1] / "firmware"
    assert "armedPin = externalConverter ? 30 : 28;" in (firmware / "BoardProfile.h").read_text()
    assert (
        "armed.Init(DaisySeed::GetPin(armedPin), GPIO::Mode::INPUT, GPIO::Pull::PULLDOWN);"
        in (firmware / "BoardIO.h").read_text().split("#ifdef AFX_C09", 1)[1].split("#else", 1)[0]
    )
    nets("C33", "+3V3 GND")
    nets("U25", "PG_OK GND MANUAL_N CT_3V3 +3V3 +3V3")
    nets("U22", "WD_OK DSP_READY RAILS_OK GND PG_OK EXT_RAILS_OK DSP_HEALTHY +3V3")
    nets("U23", "DSP_HEALTHY RAILS_OK GND CLEAR_N +3V3")
    assert pins["K1"] == {
        "1": "+5V",
        "16": "COIL_LOW",
        "4": "OUT_L",
        "6": "IN_L",
        "8": "WET_L",
        "13": "OUT_R",
        "11": "IN_R",
        "9": "WET_R",
    }
    nets("D1", "COIL_LOW GND")
    nets("C500", "+5V GND")
    assert parts["Q1"].findtext("value") == ("AO3400A" if filtered else "DMN3023L-7")
    assert parts["K1"].findtext("value") == ("G5V-2-H1 DC5" if h1 else "G5V-2 DC5")
    assert [value(x) for x in ("R29", "R30", "R31")] == (
        [10000, 3900, 34000] if filtered else [10000, 4700, 47000]
    )
    # Receiver thresholds at VCC=3 V only. Measure thresholds over the full range.
    hi = 2.70 - 0.10 - 1.92
    lo = 0.89 - 0.10 - 0.20
    r = value("R29") * 1.015
    floor = r * (25e-6 if buffered else 15e-6)
    fall = r * (100e-6 if buffered else 150e-6) * math.log((3.6 - floor) / (0.4 - floor))
    assert floor < (0.26 if buffered else 0.16) and fall < 5
    # Use 11 uA total gate-node leakage both ways. 100 uA output test
    # condition applies to settled operation with the reset clamp released.
    # C32 allows 1 uA when actively driven, 11 uA when floating.
    leak = 1e-6 if filtered else 11e-6
    tol = 0.002 if filtered else 0.015
    gate = []
    for a, b in itertools.product((0.985, 1.015), (1 - tol, 1 + tol)):
        series = value("R30") * a
        shunt = value("R31") * b
        z = series * shunt / (series + shunt)
        gate.append(
            (
                z * (2.9 / series - leak),
                z * (0.1 / series + leak),
                3.6 / series + leak,
                (3.6 + leak * shunt) / (series + shunt) if filtered else 3.6 / shunt + leak,
                shunt * 11e-6,
            )
        )
    on = min(x[0] for x in gate)
    off, clamp, load, floating = [max(x[i] for x in gate) for i in range(1, 5)]
    assert on > 2.57 and off < 0.14 and clamp < 0.001 and load < 100e-6
    # With no active high or clamp, leakage alone can violate the dry screen.
    assert floating < 0.38 if filtered else floating > 0.4
    # TPS3808G18 and G33. Include 1.5% threshold error and 2.5% rising hysteresis.
    trips = []
    for a, b, j in itertools.product((0.998, 1.002), (0.998, 1.002), (-2e-6, 2e-6)):
        top = value("R57") * a
        gain = 1 + top / (value("R58") * b)
        trips.append((1.67 * 0.985 * gain + j * top, 1.67 * 1.015 * 1.025 * gain + j * top))
    low = min(t[0] for t in trips)
    high = max(t[1] for t in trips)
    assert low < 4.5 < high < 4.75
    trip33 = 3.07 * 0.985
    rise33 = 3.07 * 1.015 * 1.025
    assert 3 < trip33 < rise33 < 3.20
    # Charge budget only. 80 uF minimum, 300 mA net discharge after trip.
    # Include an illustrative 50 us external delay in addition to typical U26.
    cap = value("C500") * 0.8
    rail_us = 1e6 * cap * (low - 1.8) / 0.300
    assert 600 < rail_us < 700
    # No relay L specification assumed. Sweep candidate values in mH and
    # use 12 V drain plateau as a conditional lower bound, supply held up.
    # Constant L, R and clamp. L/R * ln(1+R*I0/(Vclamp-Vrail)).
    coil_r = (166.7 * (1 - 0.00393 * 23) if h1 else 50) * 0.90
    peak = 5.25 / coil_r
    decay = {
        str(L): round(1000 * L / coil_r * math.log1p(peak * coil_r / (12 - 5.25)), 2)
        for L in ((50, 100, 200, 400, 500, 800) if h1 else (10, 50, 100, 200))
    }
    # Design allocation for 5 ms to stable dry, in microseconds.
    delay = 250 if filtered else 50
    remaining = {k: round(5000 - 20 - delay - v - 3000, 2) for k, v in decay.items()}
    assert remaining["100"] > 0 > remaining["500" if h1 else "200"]
    return dict(
        driver="A.U24.9",
        loads=["A.R29.1", "A.U35.2", "A.U38.2" if buffered else "P.A1.35 via J6.3"],
        buffer_datasheet_sha256="008258178704e94bd61b81ca2bf082cc16c0ba765e1afaab6a1019812e1b27b9",
        input_margin_at_3V_V=[round(lo, 3), round(hi, 3)],
        permission_floating_V=round(floor, 5),
        permission_to_400mV_us=round(fall, 3),
        high_Z_gate_11uA_V=round(floating, 5),
        leakage_for_400mV_uA=round(0.4e6 / (value("R31") * (1 + tol)), 4),
        gate_min_on_V=round(on, 4),
        gate_max_settled_off_V=round(off, 4),
        U27_max_clamp_load_mA=round(clamp * 1000, 4),
        U35_settled_load_uA=round(load * 1e6, 3),
        U26_trip_envelope_V=[round(low, 5), round(high, 5)],
        G33_trip_envelope_V=[round(trip33, 5), round(rise33, 5)],
        G33_start_spare_at_3V2_mV=round(1000 * (3.2 - rise33), 3),
        insert_to_1V8_us=round(rail_us, 2),
        illustrative_coil_decay_us_by_mH=decay,
        illustrative_remaining_us_by_mH=remaining,
        partial_power_qualified=False,
    )
