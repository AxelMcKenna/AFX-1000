"""Compare cold-start sequences. Proposals only. Keep C49 fabrication data unchanged."""

import csv
import itertools
import json
import math
import re
import subprocess
import tempfile
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

from c37_shop import table
from c49_ramp import (
    BANK_V,
    BREAKER,
    INSERT_UF,
    LOAD,
    MAX_MA,
    MIN_MA,
    OTHER_MA,
    ROOT,
    STAR_UF,
    demand,
    population,
    sampled_peak,
)

OUT = ROOT / "sequence"
# Proposed W-only changes. R30 remains on VANA, U11 remains a local sink.
PARTS = [
    ("R43", "R17", "STAR5", "PGTH"),
    ("R44", "R21", "PGTH", "GND"),
    ("R45", "R30", "REG_EN", "GND"),
    ("R46", "R28", "REG5", "INSERT_EN"),
    ("R47", "R24", "INSERT_EN", "GND"),
    ("C39", "C17", "INSERT_EN", "GND"),
]


def stock():
    population()
    with (ROOT / "orders.csv").open() as f:
        orders = list(csv.DictReader(f))
    parts = json.loads((ROOT.parent / "c46/power/components.json").read_text())
    pins = {p["ref"] + "." + str(q["number"]): q["net"] for p in parts for q in p["pins"]}
    by_ref = {p["ref"]: p for p in parts}
    assert pins["U1.3"] is None and pins["U1.4"] == "GND" and pins["U1.10"] is None
    assert by_ref["U1"]["part"] == "TPS259474LRPWR"
    result = []
    for new, donor, a, b in PARTS:
        assert new not in by_ref
        (row,) = [r for r in orders if "W." + donor in r["placements"].split()]
        remaining = int(row["paid_qty"]) - len(row["placements"].split())
        remaining -= 1 + sum(r["order"] == row["order"] for r in result)
        assert remaining >= 0
        result.append(
            dict(
                proposed=new,
                copied_from=donor,
                value=by_ref[donor]["part"],
                order=row["order"],
                net1=a,
                net2=b,
                spare_after=remaining,
            )
        )
    assert [r["value"].split()[0] for r in result] == ["22.1k", "10k", "68.1k", "124k", "100k", "100nF"]
    return result


def extremes(values):
    return [round(min(values), 5), round(max(values), 5)]


def gates():
    # kOhm, V, mA. PGTH leakage deliberately stressed to ±1 uA.
    thresholds = {}
    for name, levels in (("rise_V", (1.183, 1.223)), ("fall_V", (1.076, 1.116))):
        values = [
            v * (1 + 2.21 * a / b) + leakage * 22.1 * a
            for v, a, b, leakage in itertools.product(levels, (0.998, 1.002), (0.998, 1.002), (-0.001, 0.001))
        ]
        thresholds[name] = extremes(values)
    # PG, U11 and EN together, including an assumed PCB leakage allowance.
    enable = [
        (v / a + current) / (1 / a + 1 / b)
        for v, a, b, current in itertools.product(
            (4.3, 5.5), (67.0785, 69.1215), (67.0785, 69.1215), (-0.015, 0.015)
        )
    ]
    thresholds["released_V"] = extremes(enable)
    assert max(thresholds["rise_V"]) < 4.1 and 1.2 < min(enable) < max(enable) < 5
    return thresholds


@lru_cache(None)
def crossing(ms, fast, top=BANK_V, initial=None):
    # Linear REG5 ramp followed by constant voltage. Integrate RC analytically.
    up, down, cap, leak, threshold, start = (
        (122.14, 101.5, 0.065, 0.0005, 0.66, 0.2) if fast else (125.86, 98.5, 0.120, -0.0005, 1.1, 0)
    )
    start = start if initial is None else initial
    if start >= threshold:
        return 0.0
    parallel = up * down / (up + down)
    tau = parallel * cap
    gradient = top / ms * parallel / up
    bias = leak * parallel

    def voltage(t):
        return start + gradient * t + (bias - start - gradient * tau) * (-math.expm1(-t / tau))

    if voltage(ms) < threshold:
        end = gradient * ms + bias
        return ms + tau * math.log((end - voltage(ms)) / (end - threshold))
    lo, hi = 0, ms
    for _ in range(48):
        mid = (lo + hi) / 2
        if voltage(mid) < threshold:
            lo = mid
        else:
            hi = mid
    return hi


def evaluate(mode, top, star_ms, ms, bank, delay, limit, efficiency, fast=True, initial=None):
    pg = mode in ("pg", "split")
    rc = mode in ("rc", "split", "sense")
    timed = max(0, crossing(ms, fast, BANK_V, initial) - ms * 2.45 / BANK_V) if rc else 0
    case = (
        top,
        star_ms,
        ms,
        bank,
        top if pg else (4.116 if mode == "sense" else 1.9),
        delay + timed,
        limit,
        efficiency,
    )
    row = demand(case)
    # With PG the STAR5 charge finishes before REG5 starts. Count that first peak too.
    pre = OTHER_MA + STAR_UF * top / star_ms
    peak = max(row["demand_mA"], pre) + (0 if mode == "current" else 1)
    return peak, case


def scenarios():
    rows = []
    for mode, ms in itertools.product(("current", "rc", "pg", "split", "sense"), (0.5, 1, 2, 5, 10)):
        results = []
        for top, star, bank, delay, limit, efficiency in itertools.product(
            (4.55, 5.355), (10, 21, 58.46), (50, 108), (0, 1, 3), (MIN_MA, MAX_MA), (0.7, 0.8, 0.9)
        ):
            samples = [
                evaluate(mode, top, star, ms, bank, delay, limit, efficiency, edge) for edge in (True, False)
            ]
            results.append(max(samples))
        peak, case = max(results)
        row = demand(case)
        assert -0.001 < row["demand_mA"] - sampled_peak(case) < (3 if ms == 0.5 else 1)
        rows.append(
            dict(
                mode=mode,
                reg_ms=ms,
                cases=len(results),
                above=sum(p > BREAKER * 1000 for p, _ in results),
                worst_mA=round(peak, 3),
                margin_mA=round(BREAKER * 1000 - peak, 3),
                star_V=case[0],
                star_ms=case[1],
                bank_uF=case[3],
                input_start_V=case[4],
                switch_after_uvlo_ms=round(case[5], 5),
                limit_mA=case[6],
                efficiency=case[7],
            )
        )
    return rows


def spice_cases():
    # Check the EN crossing calculation against independent passive transient solutions.
    lines = ["C49 passive candidate only. TPS2553 EN crossing after REG5 starts."]
    measurements = {}
    tests = list(itertools.product((0.5, 1, 1.5, 2, 5, 10), (True, False), (4.927, 5.17)))
    for i, (ms, fast, top) in enumerate(tests):
        a, b, c, ic, leak, v = (
            (122.14, 101.5, 65, 0.2, 0.5, 0.66) if fast else (125.86, 98.5, 120, 0, -0.5, 1.1)
        )
        lines += [
            f"V{i} reg{i} 0 pwl(0 0 {ms}m {top})",
            f"Ru{i} reg{i} en{i} {a}k",
            f"Rd{i} en{i} 0 {b}k",
            f"C{i} en{i} 0 {c}n ic={ic}",
            f"I{i} 0 en{i} {leak}u",
        ]
        measurements[f"t{i}"] = crossing(ms, fast, top)
        lines.append(f".meas tran t{i} when v(en{i})={v} rise=1")
    lines.extend([".tran 1u 12m 0 1u uic", ".end"])
    return "\n".join(lines) + "\n", measurements


def timing():
    rows = []
    # Extra time from the instant STAR5 crosses 4.50 V until REG5 crosses 4.356 V.
    # PG delay here is the typical 12 us only, with no extra gate overdrive delay.
    for mode, top, star, ms in itertools.product(
        ("split", "sense"), (4.55, 5.355), (10, 21, 58.46), (0.5, 1, 2, 5, 10)
    ):
        start = 33.16 + 8 + star + 0.012
        if mode == "sense":
            # 4.2 V nominal ±2%, +1.5% hysteresis and 20 mV allocated for VANA.
            # 100 us tentative RESET plus enable release, not a guarantee.
            start = 33.16 + 8 + star * (4.2 * 1.02 * 1.015 + 0.020) / top + 0.100
        r = start + ms * 4.356 / 4.927
        lag = r - (33.16 + 8 + star * 4.50 / top)
        en = crossing(ms, False, 4.927)
        # Upper charge time for a 4.356 V crossing once both REG5 and U15 are ready.
        # Hold the switch off until the later of the two events in this bound.
        ins = start + max(ms, en + 3) + INSERT_UF * 4.356 / (MIN_MA - LOAD)
        rows.append(
            dict(
                mode=mode,
                star_V=top,
                star_ms=star,
                reg_ms=ms,
                latest_en_ms=round(en, 5),
                reg_at_ms=round(r, 4),
                reg_lag_ms=round(lag, 4),
                insert_by_ms=round(ins, 4),
                lag_flag=int(lag + 0.005 > 10),
                reg_flag=int(r > 110),
                insert_flag=int(ins > 116),
            )
        )
    return rows


def gate_test():
    source = (OUT / "sense.cir").read_text()
    tests = []
    for step in ("1u", "0.25u"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sense.cir"
            path.write_text(source.replace(".tran 1u 135m 0 1u", f".tran {step} 135m 0 {step}"))
            run = subprocess.run(["ngspice", "-b", path], text=True, capture_output=True, check=True)
        values = {k: float(t) for k, t in re.findall(r"^(\w+)\s+=\s+([-+0-9.eE]+)", run.stdout, re.M)}
        assert 4.4 < values["enabled"] < 4.43 and 1.2 < values["running"] < 5.5
        assert 0 < values["kill_time"] < 20e-9 and max(values["before"], values["stopped"]) < 0.4
        assert 1.73 < values["short_off"] < 1.75 and values["long_off"] < 0.06
        assert 0.0174 < values["clear_time"] < 0.0176
        tests.append(values)
    for key in (
        "enabled",
        "running",
        "before",
        "stopped",
        "short_off",
        "long_off",
        "clear_time",
        "kill_time",
    ):
        assert math.isclose(tests[0][key], tests[1][key], rel_tol=0.001)
    print("Both ideal sink and interruption fixtures passed at 1 and 0.25 us step ceilings")


def verify(save=False, spice=False):
    proposed = stock()
    gates_result = gates()
    cases = scenarios()
    times = timing()
    for file, data in (("parts", proposed), ("demand", cases), ("timing", times)):
        table(OUT / (file + ".csv"), data, save)
    source, expected = spice_cases()
    deck = OUT / "enable.cir"
    if save:
        deck.write_text(source)
    assert deck.read_text() == source
    if spice:
        run = subprocess.run(["ngspice", "-b", deck], text=True, capture_output=True, check=True)
        observed = {k: float(t) * 1000 for k, t in re.findall(r"^(t\d+)\s+=\s+(\S+)", run.stdout, re.M)}
        assert observed.keys() == expected.keys(), run.stderr
        error = max(abs(expected[k] - v) for k, v in observed.items())
        assert error < 0.0001, error
        gate_test()
        print(f"{len(expected)} ngspice checks, worst EN crossing difference {error * 1e6:.1f} ns")

    # Continuous-delay upper bound in two regions for a settled local input.
    # Through 1.9 ms, the fastest enable crossing still follows the end of
    # the ramp. At longer durations count both branches at once.
    split = 1.9
    assert crossing(split, True) > split

    def bound(ms, simultaneous, vin):
        output = 108 * BANK_V / ms
        peak = output + MAX_MA if simultaneous else max(output, MAX_MA)
        return OTHER_MA + 1 + peak * BANK_V / (0.7 * vin)

    limits = [round(max(bound(1, False, v), bound(split, True, v)), 3) for v in (4.45, 4.55)]
    assert max(limits) < BREAKER * 1000
    # Initial charge and a short ramp are independent counterexamples.
    retained = evaluate("split", 4.55, 21, 1, 108, 0, MAX_MA, 0.7, initial=1.74)[0]
    fast = evaluate("split", 4.55, 21, 0.5, 108, 0, MAX_MA, 0.7)[0]
    assert min(retained, fast) > BREAKER * 1000
    counts = {
        mode: sum(r["above"] for r in cases if r["mode"] == mode and r["reg_ms"] >= 1)
        for mode in ("current", "rc", "pg", "split", "sense")
    }
    assert counts == {"current": 228, "rc": 152, "pg": 3, "split": 0, "sense": 0}
    # While STAR5 is ramping, Vreg/Vin increases to the end of the
    # shorter ramp. Extending STAR5 linearly beyond that instant gives an
    # upper bound on the ramp-only peak. The function of slew is convex.
    sense_bound = max(
        OTHER_MA + 1 + STAR_UF * rate + load * BANK_V / (0.7 * (4.116 + rate * duration))
        for rate in (0, 5.355 / 10)
        for duration, load in [(1, 108 * BANK_V), (split, 108 * BANK_V / split + MAX_MA)]
    )
    assert sense_bound < BREAKER * 1000
    # Independently sweep near the transition where charging can overlap.
    for i in range(100, 1001):
        for star in (10, 21, 58.46):
            peak, _ = evaluate("sense", 5.355, star, i / 100, 108, 0, MAX_MA, 0.7)
            assert peak <= sense_bound + 0.001
    warm = evaluate("sense", 5.355, 10, 1, 108, 0, MAX_MA, 0.7, initial=1.74)[0]
    assert warm > BREAKER * 1000
    sense = [r for r in times if r["mode"] == "sense"]
    assert not any(r["lag_flag"] or r["reg_flag"] or r["insert_flag"] for r in sense)
    assert sum(r["lag_flag"] for r in times) == 6
    delta = (Decimal("0.631") * Decimal("1.856944") * Decimal("1.15")).quantize(Decimal(".01"))
    assert delta == Decimal("1.35")
    return dict(
        status="Unrouted sensitivity study. No change to C49.",
        **gates_result,
        above_reference_per_864=counts,
        bound_at_4450_4550_mA=limits,
        sense_bound_mA=round(sense_bound, 3),
        sense_precharged_mA=round(warm, 3),
        sense_latest_lag_ms=max(r["reg_lag_ms"] for r in sense),
        sense_latest_insert_ms=max(r["insert_by_ms"] for r in sense),
        sense_added_NZD_if_combined=str(delta),
        pg_precharged_mA=round(retained, 3),
        pg_half_ms_mA=round(fast, 3),
        lag_flags={
            mode: sum(r["lag_flag"] for r in times if r["mode"] == mode) for mode in ("split", "sense")
        },
        timing_cases=len(times),
        worst_lag_ms=max(r["reg_lag_ms"] for r in times),
        latest_insert_ms=max(r["insert_by_ms"] for r in times),
    )


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", action="store_true")
    args = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    print(json.dumps(verify(args.save, True), indent=2))
