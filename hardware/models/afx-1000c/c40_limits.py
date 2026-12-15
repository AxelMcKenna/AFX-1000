"""Tie the C40 trip and charge screens to loaded C39 operation and W components."""

import itertools
import json
import math

from c37_transfer import corners, span
from c40_design import BASE, POWER
from c40_fault import WINDOWS


def check():
    p = {row["ref"]: row for row in json.loads((POWER / "components.json").read_text())}
    for ref, nets in {
        "R39": "LIMITED5 INSERT5",
        "R40": "I_MON I_AVG",
        "R41": "REF25 I_TRIP",
        "R42": "I_TRIP GND",
        "C38": "I_AVG GND",
        "U16": "GND GND PROTECTED LIMITED5 INSERT5 I_MON",
        "U17": "BAD_N GND I_TRIP I_AVG PROTECTED",
    }.items():
        assert [pin["net"] for pin in p[ref]["pins"]] == nets.split()
    assert [p[k]["part"] for k in ("R39", "R40", "R41", "R42", "C38")] == [
        "0.040R 1%",
        "365k 1%",
        "10k 0.1%",
        "10k 0.1%",
        "100nF X7R 25V",
    ]
    assert p["U16"]["part"] == "INA190A4IDCKR" and p["U17"]["part"] == "TLV9021DCKR"
    insert = json.loads((BASE / "c39/checks.json").read_text())["loaded_dc"]
    allocation = insert["upper_mA"]["running"]
    assert allocation < 115
    parts = {r["ref"]: r for r in json.loads((BASE / "c39/audio/components.json").read_text())}
    feed = {"VIN5", "FUSED5", "+5V"}
    caps = {
        r
        for r, part in parts.items()
        if r.startswith("C") and feed.intersection(pin["net"] for pin in part["pins"])
    }
    assert caps == {"C500", "C504", "C30", "C400", "C501"}
    assert [parts[k]["part"].split()[0] for k in sorted(caps)] == [
        "100nF",
        "100nF",
        "100uF",
        "100nF",
        "4.7uF",
    ]
    assert [parts[k]["part"] for k in ("R57", "R58")] == ["4.99k 0.1%", "3.01k 0.1%"]
    catalogue = 100 * 1.2 + 4.7 * 1.1 + 3 * 0.1 * 1.1
    assert catalogue < 130
    (low, high), (fast, slow) = WINDOWS["C40"]
    transfer = span(corners(10000, 10000))
    assert low < transfer[0] < transfer[1] < high
    tau = [365 * 0.985 * 0.09, 365 * 1.015 * 0.11]
    assert fast < tau[0] < tau[1] < slow
    baseline = 115.03
    charge = 130 * 5.17
    worst_switch = (130 + 0.12) * 5.17 / (362 - baseline)
    arbitrary = baseline + charge / fast
    assert worst_switch < 3 and arbitrary < low

    def pulse(width):
        rise = (456 - baseline) * -math.expm1(-width / fast)
        gap = -fast * math.log1p(-rise / (low - baseline)) - width

        def peak(t):
            return round(baseline + rise / -math.expm1(-(width + t) / fast), 4)

        return dict(
            width_ms=round(width, 5),
            single_peak_mA=round(baseline + rise, 4),
            periodic_30ms_mA=peak(30),
            periodic_50ms_mA=peak(50),
            periodic_100ms_mA=peak(100),
            critical_gap_ms=round(gap, 4),
        )

    full = pulse(charge / (456 - baseline))
    stress = pulse(3)
    assert full["periodic_30ms_mA"] < low and stress["single_peak_mA"] < low < stress["periodic_30ms_mA"]
    assert stress["periodic_100ms_mA"] < low < stress["periodic_50ms_mA"]
    # Independent rectangular-current calculation. Starting at zero is slower
    # than starting with an active load. No response delay added here.
    path = 1 / 3 + 0.135 + 0.055 + 0.5 + 0.02
    dc = 4750 / (27 + path)
    threshold = high / -math.expm1(-150 / slow)
    cross = -slow * math.log1p(-high / dc)
    assert 0 < cross < 150 and 27 < 4750 / threshold - path < 28
    # Compare physical installed trip settings with the prior network.
    options = []
    for top, bottom in itertools.product([6190, 8450, 9100, 10000], repeat=2):
        maximum = 2.5 * 1.0025 / ((top + bottom) * 0.998) * 1e6
        bounds = span(corners(top, bottom))
        if maximum < 172 and low <= bounds[0] and bounds[1] <= high:
            options.append([top, bottom])
    assert [10000, 10000] in options
    return dict(
        trip_mA=transfer,
        nominal_trip_mA=156.25,
        accepted_mA=[low, high],
        minimum_sense_uV=round(transfer[0] * 40.9, 2),
        maximum_sense_uV=round(transfer[1] * 39.4, 2),
        divider_max_uA=round(2.5 * 1.0025 / 19960 * 1e6, 3),
        filter_ms=[round(t, 5) for t in tau],
        accepted_ms=[fast, slow],
        calculated_running_mA=allocation,
        allocated_mA=115,
        maximum_catalogue_uF=round(catalogue, 2),
        upper_uF=130,
        full_limit_ms=round(worst_switch, 5),
        charge_uC=charge,
        no_other_discharge_peak_mA=round(arbitrary, 4),
        charge_pulse=full,
        three_ms_pulse=stress,
        remote_27_mA=round(dc, 4),
        from_zero_crossing_ms=round(cross, 4),
        equivalent_150ms_limit_ohm=round(4750 / threshold - path, 4),
    )
