"""Offline C33 sustained-load envelope. No hardware interaction or safety clearance."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def limits(r_kohm):
    # TPS2553-1 DBV equations 1 and 3 with 0.2% total resistor tolerance.
    return 25.230 / (r_kohm * 1.002) ** 1.016, 22.980 / (r_kohm * 0.998) ** 0.94


def analyse():
    checks = json.loads((ROOT / "checks.json").read_text())
    info = checks["supply"]["branch"]
    assert checks["assembly"]["power"] == "C33"
    assert [round(x, 6) for x in limits(64.9)] == info["limit_A"]
    with (ROOT / "power/bom.csv").open() as f:
        parts = {r["Reference"]: r["Part_or_value"] for r in csv.DictReader(f)}
    assert parts["R38"] == "64.9k 0.1%" and parts["U15"] == "TPS2553DBVR-1"
    assert checks["fault"]["stress_trips_per_8"]["run_15"] == 0
    # Two separate adverse cases. Use the highest steady voltage to size
    # startup, then the lowest for guaranteed detection. Ignore path loss
    # in the latter to give a replacement current threshold every advantage.
    high, low = 5.170, 4.927
    sense = 30e-6
    run = 0.300 + sense
    start = 0.125 + sense + info["downstream_cap_limit_uF"] * 1e-6 * high / 0.003
    easiest = low / 15 + sense
    # Both curves are strictly decreasing, so their inverse endpoints
    # bound every R38, including values between preferred resistor values.
    max_start = (25.230 / start) ** (1 / 1.016) / 1.002
    max_run = (25.230 / run) ** (1 / 1.016) / 1.002
    min_fault = (22.980 / easiest) ** (1 / 0.94) / 0.998
    assert run < easiest < start < limits(64.9)[0]
    assert 64.9 < max_start < max_run < min_fault
    # Upper estimate of heat in a single resistive shunt across the branch.
    # Other insert consumption must be a sustained lower bound. Use zero
    # for sign-off, since logic may reset or turn the relays off.
    matrix = []
    for base_ma in (0, 50, 115, 125, 180, 300):
        remaining = 0.456 - base_ma / 1000  # ignore sense to bound shunt heat above
        matrix.append(
            dict(
                other_mA=base_ma,
                possible_shunt_mA=round(remaining * 1000, 3),
                shunt_upper_W=round(high * remaining, 6),
            )
        )
    assert abs(info["assumed_upper_steady_W"] - matrix[0]["shunt_upper_W"]) < 0.0001
    # A regulated 5 V supply driving a fixed load R via bad contact r:
    # P_contact=V²r/(R+r)², maximised at r=R. No universal connector
    # bound follows for active loads, arcing or backfeed.
    load = 5.0 / 0.300
    return dict(
        scope="Conditional electrical envelope only. Require measured thermal evidence.",
        minimum_start_mA=round(start * 1000, 4),
        maximum_threshold_for_15ohm_at_low_line_mA=round(easiest * 1000, 4),
        R38_max_for_start_kohm=round(max_start, 5),
        R38_max_for_run_kohm=round(max_run, 5),
        R38_min_for_trip_kohm=round(min_fault, 5),
        current_only_solution=False,
        sustained_shunt=matrix,
        example_15ohm_high_line_W=round(high**2 / 15, 6),
        example_series_contact_peak_W=round(high**2 / (4 * load), 6),
        example_contact_ohm=round(load, 5),
    )


if __name__ == "__main__":
    print(json.dumps(analyse(), indent=2))
