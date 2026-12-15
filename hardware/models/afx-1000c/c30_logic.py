"""Check the physical D28 path and conditional AHCT gate margins for the C30 insert."""

import itertools
import json
import math

from c30_build import BASE, NEW, PREV, rows

from hardware.electronics.common.netlists import number


def check(parts, pins):
    def value(ref):
        return number(parts[ref].findtext("value"))

    def nets(ref, names):
        assert len(pins[ref]) == len(names.split())
        for i, n in enumerate(names.split(), 1):
            actual = pins[ref][str(i)]
            assert actual.startswith("unconnected-") if n == "-" else actual == n, (ref, i, actual)

    assert parts["U35"].findtext("value") == NEW
    assert parts["U35"].findtext("footprint") == "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm"
    nets("U35", "RELAY_PERMISSION PERMISSION_N PERMISSION_N CONTACTS_DRIVE GND - GND - GND - GND - GND +5V")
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
    nets("J_BP2", "HEARTBEAT DSP_READY RELAY_PERMISSION SEND +3V3 GND")
    assert {(r, n) for r in parts for n, v in pins[r].items() if v == "RELAY_PERMISSION"} == {
        ("U24", "9"),
        ("R29", "1"),
        ("U35", "1"),
        ("J_BP2", "3"),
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
    # TI SCLS246T table 6.5. Require measurements at actual U24 drive,
    # ground offset and load. 100 mV covers offset, noise and uncertainty.
    hi = 2.7 - 0.1 - 2.1
    lo = 0.5 - (0.2 + 0.1)
    assert hi > 0.45 and lo > 0.19
    # U24 high impedance with D28 pull-down absent, 5 uA positive leakage
    # total and 150 pF. No benefit taken for the processor's pull-down.
    r = value("R29") * 1.015
    floor = r * 5e-6
    fall_us = r * 150e-6 * math.log((3.6 - floor) / (0.4 - floor))
    assert floor < 0.4 and fall_us < 25
    # Use 8 mA VOH conservatively. 50 uA VOL for the settled gate only.
    # Allow 2 uA sink or source at the relay gate including U27 leakage.
    gate = []
    for a, b in itertools.product((0.985, 1.015), repeat=2):
        series = value("R30") * a
        shunt = value("R31") * b
        z = series * shunt / (series + shunt)
        gate.append((z * (3.8 / series - 2e-6), z * (0.1 / series + 2e-6), 5.5 / series + 2e-6))
    on = min(t[0] for t in gate)
    off = max(t[1] for t in gate)
    clamp = max(t[2] for t in gate)
    assert on > 3.4 and off < 0.12 and clamp < 0.001
    # TPS3808G18. Negative-going threshold, worst rising hysteresis and
    # assumed two-sided SENSE current. Keep the low-voltage gap visible.
    trips = []
    for a, b, j in itertools.product((0.998, 1.002), (0.998, 1.002), (-2e-6, 2e-6)):
        top = value("R57") * a
        gain = 1 + top / (value("R58") * b)
        trips.append((1.67 * 0.985 * gain + j * top, 1.67 * 1.015 * 1.025 * gain + j * top))
    low = min(t[0] for t in trips)
    high = max(t[1] for t in trips)
    assert low < 4.5 < high < 4.75
    # Even ideal resistors and zero bias cannot meet both limits for all corners.
    best = 4.5 * 1.015 * 1.025 / 0.985
    assert best > 4.75
    # Study only. TPS389001 is WSON with a different pinout and CT function.
    alt = []
    for a, b, j in itertools.product((0.998, 1.002), (0.998, 1.002), (-100e-9, 100e-9)):
        top = 9090 * a
        target = 1.15 * (1 + top / (value("R58") * b))
        alt.append((target * 0.99 + j * top, target * 1.01 * 1.00825 + j * top))
    candidate = [min(t[0] for t in alt), max(t[1] for t in alt)]
    assert 4.5 < candidate[0] < candidate[1] < 4.75
    return {
        "driver": "A.U24.9",
        "loads": ["A.R29.1", "A.U35.1", "P.A1.35 via J6.3"],
        "ahct_datasheet_sha256": "5b6f5446ef14bd518b9c9b714ba05f816d562ea3a986ed1fc78bde272c1288c3",
        "input_margin_V": [round(lo, 3), round(hi, 3)],
        "floating_floor_V": round(floor, 4),
        "floating_to_400mV_us": round(fall_us, 3),
        "gate_min_on_V": round(on, 4),
        "gate_max_settled_off_V": round(off, 4),
        "U27_max_clamp_load_mA": round(clamp * 1000, 4),
        "U26_min_falling_V": round(low, 5),
        "U26_max_rising_V": round(high, 5),
        "U26_gap_to_U35_floor_mV": round(1000 * (4.5 - low), 3),
        "ideal_rising_if_falling_4V5_V": round(best, 5),
        "study_only_TPS389001_9090_3010_V": [round(x, 5) for x in candidate],
        "partial_power_qualified": False,
    }
