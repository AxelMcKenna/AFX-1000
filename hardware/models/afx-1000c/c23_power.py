"""Coordinate the two C23 trip settings. These screens are conditional on bench checks."""

import hashlib
import itertools
import math

import c22_dc as dc
from c23_design import POWER, board, contract
from c23_startup import FLOOR, WATTS

LIMIT_LOW = 0.420
LIMIT_HIGH = 0.545
R5, R10, R15 = 54900, 100000, 1300


def trip_window(excursion):
    # C11 is referenced to STAR5, not ground. Bound its charge at high Vcc
    # followed by a downward step at the trip instant (fast), and vice versa.
    # At fixed Vcc, C11 voltage approaches Vcc - VOL +/- Iin*R10.
    low, high = 4.50, 4.50 + excursion
    assert 0 <= excursion <= 1
    fast, slow = R10 * 0.985, R10 * 1.015
    r9, r14 = 10000 * 1.015, 2200 * 1.015
    initial = (2 * r9 + slow) * 1e-6
    peak = high + fast * 1e-6
    trough = low - 0.18 - slow * 1e-6
    early = fast * 4.15e-6 * math.log((peak - initial) / (peak - (0.45 * low - r14 * 1e-6)))
    # Adverse charge-up after opposite leakage. Include maximum FAULT deglitch.
    gap = trough - (0.80 * high + r14 * 1e-6)
    late = slow * 5.17e-6 * math.log((trough + initial) / gap) + 0.011 if gap > 0 else None
    return early, late


def timing():
    # TPS2553 equations 1 and 3. Use rounded outward bounds in the DC model.
    lo = 25.230 / (R5 / 1000 * 1.015) ** 1.016
    hi = 22.980 / (R5 / 1000 * 0.985) ** 0.94
    assert LIMIT_LOW < lo < hi < LIMIT_HIGH and WATTS < FLOOR * LIMIT_LOW * 0.70
    load = 24.96 * (0.026 + 24.96 / 9850.5)
    # Charge a maximum C7 before allowing power for both 24 V reservoirs.
    c7 = 47e-6 * 1.20 * 5.355 / LIMIT_LOW
    charge = c7 + 0.5 * 320e-6 * 1.20 * 24.96**2 / (WATTS - load)
    steady = trip_window(0)
    early, late = trip_window(0.10)
    fail, unbounded = trip_window(1)
    assert fail < charge < early < steady[0] < steady[1] < late and unbounded is None
    return dict(
        limit_low_A=lo,
        limit_high_A=hi,
        boost_available_W=WATTS,
        energy_charge_ms=charge * 1000,
        C7_ms=c7 * 1000,
        steady_early_ms=steady[0] * 1000,
        steady_late_ms=steady[1] * 1000,
        excursion_V=0.10,
        early_ms=early * 1000,
        late_ms=late * 1000,
        early_margin_ms=(early - charge) * 1000,
        branch_energy_J=5.5 * LIMIT_HIGH * late,
        adverse_step_V=1,
        adverse_early_ms=fail * 1000,
        adverse_late_ms=unbounded,
    )


def check(mesh=False):
    # The whole file is compared, including zones, fills, drills, traces and vias.
    pcb = POWER / "power.kicad_pcb"
    assert pcb.read_text() == board()
    parts = {p["ref"]: p["part"] for p in contract()}
    for ref, ohms in (("R5", R5), ("R10", R10), ("R15", R15)):
        assert float(parts[ref].split("k")[0]) * 1000 == ohms
    data = dc.copper(mesh)
    return evaluate(data, pcb, "C22", timing())


def evaluate(data, pcb, revision, window, fuse_pair=(200, 290)):
    low, high = dc.feedback()
    # TPS259474L section 7.3.5.2. The exact 1.30k corner is not tabulated.
    floor = 3334 / (R15 * 1.002) * 0.88
    ceiling = 3334 / (R15 * 0.998) * 1.12
    cases = dict(
        nominal=dc.scenario(data, 5100, 500 * (1 + 22100 / 2430), extra=0, eff=0.9, contact=10),
        low=dc.scenario(data, 4845, low),
        warm_fuse=dc.scenario(data, 4845, low, fuse=fuse_pair[1]),
        full=dc.scenario(data, 4845, high),
        light=dc.scenario(data, 5355, high, seed=0.10, led=0, insert=0.01, extra=0, eff=0.70),
        dark_start=dc.scenario(data, 4845, high, limit=LIMIT_HIGH, led=0.03, insert=0.158, coils=False),
        lit_start=dc.scenario(data, 4845, high, limit=LIMIT_HIGH, insert=0.158, coils=False),
        recovery=dc.scenario(data, 4845, high, limit=LIMIT_HIGH),
        low_source=dc.scenario(data, 4750, low),
        excess_path=dc.scenario(data, 4845, high, limit=LIMIT_HIGH, extra=30),
        excess_load=dc.scenario(data, 4845, high, limit=LIMIT_HIGH, seed=0.95136),
    )
    assert cases["low_source"]["local_mV"]["latch"] < 4500
    assert cases["excess_path"]["local_mV"]["boost"] < 4450
    assert cases["excess_load"]["input_A"] > floor
    for key, row in cases.items():
        if key not in ("low_source", "excess_path", "excess_load"):
            assert row["margin_mV"] > 0 and row["input_A"] < floor
    checks = []
    for source, target, fuse, grid, contact, extra, limit in itertools.product(
        (4845, 5100, 5355), (low, high), fuse_pair, (0, 1), (10, 20), (0, 20), (None, LIMIT_LOW, LIMIT_HIGH)
    ):
        row = dc.scenario(
            data, source, target, fuse=fuse, grid=grid, contact=contact, extra=extra, limit=limit
        )
        assert row["local_mV"]["F1_out"] < 5250 and max(row["local_mV"].values()) < 5500
        checks.append(row)
    worst = max(row["input_A"] for row in checks)
    minimum = min(row["margin_mV"] for row in checks)
    assert minimum > 0 and 3334 / 1430 * 0.88 / 1.002 < worst < floor < ceiling < 3

    def trim(obj):
        if isinstance(obj, dict):
            return {k: trim(v) for k, v in obj.items()}
        return round(float(obj), 6) if obj is not None else None

    return dict(
        pcb_sha256=hashlib.sha256(pcb.read_bytes()).hexdigest(),
        copper_inherited_from=revision,
        full_load_cases=len(checks),
        **trim(
            dict(
                cases=cases,
                breaker_floor_A=floor,
                breaker_ceiling_A=ceiling,
                max_current_A=worst,
                breaker_margin_mA=1000 * (floor - worst),
                minimum_margin_mV=minimum,
                maximum_U4_loss_W=max(row["regulator_loss_W"] for row in checks),
                max_operating_A=max(row["input_A"] for row in checks if row["boost_A"] < LIMIT_LOW),
                timing=window,
            )
        ),
    )


if __name__ == "__main__":
    result = check()
    for name, row in result.pop("cases").items():
        print(name, row["input_A"], row["margin_mV"], row["local_mV"]["boost"])
    print(result)
