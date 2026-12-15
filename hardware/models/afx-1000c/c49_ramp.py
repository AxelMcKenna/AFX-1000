"""C49 cold-start demand with a rising supply at W.U4. No regulator loop simulation."""

import itertools
import json
from collections import defaultdict

import numpy as np
from c37_shop import table
from c48_source import BREAKER
from c49_fault import CHARGE, MAX_MA, MIN_MA, ROOT

BANK_V = 5.17
INSERT_UF = CHARGE + 0.12
LOAD = 25.53
STAR_UF = 564 + 1.2 * (24 + 26.1)
OTHER_MA = 851.36 + 30 + 20


def population():
    parts = json.loads((ROOT.parent / "c46/power/components.json").read_text())
    pins = {p["ref"] + "." + str(pin["number"]): pin["net"] for p in parts for pin in p["pins"]}
    values = {p["ref"]: p["part"] for p in parts}
    for net, group in [
        ("STAR5", "U1.6 U4.5 R16.1"),
        ("VANA", "R16.2 R30.1 C17.1 U4.7 U4.8"),
        ("REG_EN", "R30.2 U4.6 U11.4"),
        ("KILL", "U11.2"),
        ("REG5", "U4.1 U15.1 U15.3"),
        ("READY", "U7.1 U3.1 U3.10"),
        ("BOOST_EN", "U3.11 U2.3"),
    ]:
        assert all(pins[key] == net for key in group.split()), net
    assert values["R16"] == "100 1%" and values["R30"] == "68.1k 1%"
    assert values["U4"] == "TPS63000DRCR" and values["U15"] == "TPS2553DBVR-1"


def demand(case):
    top, star_ms, reg_ms, bank, enable, delay, limit, efficiency = case
    # Local U4 voltage follows an imposed linear STAR5 ramp. t=0 when
    # REG5 starts rising. No credit for source-side capacitance or a lower
    # controller load. All slopes V/ms, capacitances uF and currents mA.
    star_rate = top / star_ms
    rate = BANK_V / reg_ms
    end = (top - enable) / star_rate
    start = 2.45 / rate + delay
    # Ideal switch immediately supplies its limit once enabled. A delayed
    # enable can put the entire charge event after REG5 has reached its target.
    slope = (limit - LOAD) / INSERT_UF
    finish = start + BANK_V / slope
    if finish < reg_ms:
        finish = slope * start / (slope - rate)
        assert start < finish < reg_ms
    assert abs((finish - start) * slope - min(finish * rate, BANK_V)) < 1e-8
    assert (finish - start) < 3
    points = sorted({0, end, start, finish, reg_ms})
    samples = []
    delivered = 0.0
    for a, b in zip(points, points[1:]):
        branch = 0 if a < start else limit if a < finish else LOAD + (INSERT_UF * rate if a < reg_ms else 0)
        output = branch + (bank * rate if a < reg_ms else 0)
        delivered += output * (b - a)
        common = OTHER_MA + (STAR_UF * star_rate if a < end else 0)
        # Output demand is constant and Vout/Vin monotone on each segment.
        # Evaluate both limits at every discontinuity.
        for t in (a, b):
            vin = min(top, enable + t * star_rate)
            vout = min(BANK_V, t * rate)
            converter = output * vout / (vin * efficiency)
            samples.append((common + converter, vin, vout, t, converter, branch))
    # Account for all output charge through the final event, including
    # the insert load after W.U15 begins conducting.
    required = (bank + INSERT_UF) * BANK_V + LOAD * (points[-1] - start)
    assert abs(delivered - required) < 1e-8
    total, vin, vout, time, converter, branch = max(samples)
    return dict(
        star_V=top,
        star_ms=star_ms,
        reg_ms=reg_ms,
        bank_uF=bank,
        start_V=enable,
        switch_delay_ms=delay,
        limit_mA=limit,
        efficiency=efficiency,
        demand_mA=round(total, 3),
        margin_mA=round(BREAKER * 1000 - total, 3),
        at_ms=round(time, 6),
        vin_V=round(vin, 6),
        reg_V=round(vout, 6),
        u4_input_mA=round(converter, 3),
        u15_mA=round(branch, 3),
        limiting_ms=round(finish - start, 5),
    )


def sampled_peak(case):
    # Independent 0.5 us check via stored charge, without solving for
    # crossover or enumerating the segment boundaries used by demand().
    top, duration, length, bank, initial, delay, limit, efficiency = case
    dt = 0.0005
    t = np.arange(0, length + delay + 3, dt)
    vin = np.minimum(top, initial + top * t / duration)
    reg = np.minimum(BANK_V, t * BANK_V / length)
    enabled = np.maximum(0, t - 2.45 * length / BANK_V - delay)
    local = np.minimum(reg, enabled * (limit - LOAD) / INSERT_UF)
    charge = bank * reg + INSERT_UF * local + LOAD * enabled
    ratio = (reg[:-1] + reg[1:]) / (vin[:-1] + vin[1:])
    feed = OTHER_MA + np.diff(charge) / dt * ratio / efficiency + STAR_UF * np.diff(vin) / dt
    return float(feed.max())


def verify(save=False):
    population()
    # Separate dimensional check at 1 ms before U15 can leave current limit.
    sample = demand((5.355, 21, 1, 108, 1.9, 0, 305, 0.8))
    expected = OTHER_MA + STAR_UF * 0.255 + (108 * 5.17 + 305) * 5.17 / (0.8 * 2.155)
    assert abs(sample["demand_mA"] - expected) < 0.00051
    groups = defaultdict(list)
    for case in itertools.product(
        (4.55, 5.355),
        (10, 21, 58.46),
        (1, 2, 5, 10),
        (50, 108),
        (1.9, 4.45),
        (0, 1, 3),
        (MIN_MA, MAX_MA),
        (0.7, 0.8, 0.9),
    ):
        row = demand(case)
        assert -0.001 < row["demand_mA"] - sampled_peak(case) < 1, case
        groups[case[4], case[2], case[3], case[-1]].append(row)
    worst = []
    for _, group in sorted(groups.items()):
        peak = max(group, key=lambda r: r["demand_mA"])
        worst.append(
            dict(**peak, scenarios=len(group), above_reference=sum(r["margin_mA"] < 0 for r in group))
        )
    table(ROOT / "cold-demand.csv", worst, save)
    results = []
    for start in (1.9, 4.45):
        rows = [r for r in worst if r["start_V"] == start]
        results.append(
            dict(
                start_V=start,
                cases=sum(r["scenarios"] for r in rows),
                above_reference=sum(r["above_reference"] for r in rows),
                peak_requested_mA=max(r["demand_mA"] for r in rows),
            )
        )
    assert results[0]["above_reference"] > results[1]["above_reference"] > 0
    return results
