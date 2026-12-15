"""Tolerance screens for the independent C25 startup inhibit, arming and shutdown."""

import itertools

import c22_dc
import c23_power
from c25_design import POWER, ROOT, contract
from c25_ports import NETS


def timing(last_limit_ms):
    parts = {p["ref"]: p["part"] for p in contract()}
    for ref, k in {
        "R5": 54.9,
        "R8": 100,
        "R9": 10,
        "R10": 130,
        "R13": 100,
        "R14": 93.1,
        "R15": 1.3,
        "R19": 100,
        "R20": 68.1,
        "R21": 10,
    }.items():
        assert float(parts[ref].split("k")[0]) == k
    # The 100k pullup has to drive both U3 inputs, U7 leakage and the board.
    ready_high = 4.5 - 101500 * (2 + 0.3 + 1) * 1e-6
    assert ready_high > 3.15 and 0.4 < 0.9
    # At least 180 ms from crossing to enable. Allow power ramp to take 50 ms
    # from supervisor release threshold to 4.50 V. Check on actual hardware.
    uv = [
        ref * (1 + a / b) + leakage * a
        for ref, a, b, leakage in itertools.product(
            (0.405 * 0.98, 0.405 * 1.02 * 1.03),
            (93100 * 0.998, 93100 * 1.002),
            (10000 * 0.998, 10000 * 1.002),
            (-50e-9, 50e-9),
        )
    ]
    assert 3.99 < min(uv) < max(uv) < 4.45
    # Code 6, POL=0. Allow 10 nA at DIV and 50 nA for the board.
    ratios = [
        b / (a + b) * (1 + leakage * a / 4.5)
        for a, b, leakage in itertools.product(
            (98500, 101500), (68100 * 0.985, 68100 * 1.015), (-60e-9, 60e-9)
        )
    ]
    assert min(ratios) > 6.5 / 16 - 0.015 and max(ratios) < 6.5 / 16 + 0.015
    # +/-3% timer, +/-1.5% resistor, additional +/-1% reserve for jitter,
    # leakage at SET and board effects. This last allowance requires testing.
    nominal = 262144 * 130 / 50 / 1000
    early = nominal * 0.97 * 0.985 * 0.99
    late = nominal * 1.03 * 1.015 * 1.01
    # Independent allowances for boost command lag, FAULT_N release and solver step.
    clear = last_limit_ms + 50 + 11 + 1
    assert early - clear > 49.47
    # The release deglitch is not an additional delay on a fault held from start.
    assert late + 1 < 905 and 11 + 1 < early
    return dict(
        ready_high_V=ready_high,
        supervisor_min_V=min(uv),
        supervisor_max_V=max(uv),
        divider_min=min(ratios),
        divider_max=max(ratios),
        nominal_arm_ms=nominal,
        earliest_arm_ms=early,
        latest_arm_ms=late,
        startup_clear_budget_ms=clear,
        startup_reserve_ms=early - clear,
        held_from_start_ms=late + 1,
        armed_overload_ms=12,
        held_from_start_J=5.5 * 0.545 * (late + 1) / 1000,
        armed_overload_J=5.5 * 0.545 * 0.012,
    )


def check(startup, mesh=False):
    data = c22_dc.copper(mesh, root=ROOT, nets=NETS, flag="--c25")
    times = timing(max(r["last_limit_from_ramp_ms"] for r in startup.values()))
    result = c23_power.evaluate(data, POWER / "power.kicad_pcb", "C25", times)
    result["copper_revision"] = result.pop("copper_inherited_from")
    return result
