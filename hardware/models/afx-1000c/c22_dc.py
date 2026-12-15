"""Solve the constant-power input to the C22 insert converter with six shared returns."""

import hashlib
import itertools
import json
import math
import subprocess

import c21_dc as dc
import numpy as np
from c22_design import ROOT
from c22_ports import NETS
from c22_startup import FLOOR, WATTS


def copper(mesh, *, root=ROOT, nets=NETS, flag="--c22"):
    old = json.loads((dc.ROOT / "copper.json").read_text())
    data = json.loads((root / "copper.json").read_text())
    assert data["sha256"] == hashlib.sha256((root / "power/power.kicad_pcb").read_bytes()).hexdigest()
    assert set(data["nets"]) == {key[2:] for key in nets}
    for net, runs in data["nets"].items():
        key = "W." + net
        assert [r["pitch"] for r in runs] == ([8, 10] if net == "GND" else [20, 22])
        for r in runs:
            z = np.array(r["mOhm"])
            assert r["ports"] == nets[key].split() and z.shape == (len(r["ports"]) - 1,) * 2
            assert np.allclose(z, z.T) and min(np.linalg.eigvalsh(z)) > 0
            if mesh:
                live = subprocess.check_output(
                    ["/usr/bin/python3", ROOT.parent / "c21_mesh.py", flag, key, str(r["pitch"])]
                )
                assert json.loads(live) == r
    return dict(W=data, P=old["N"], A=old["A"])


def feedback():
    # 0.1% resistors plus 0.1% drift, both signs of 100 nA FB error,
    # 0.5% each for line and load. Residual switching ripple is tested separately.
    limits = []
    for a, b, ref, err, reg in itertools.product(
        (0.998, 1.002), (0.998, 1.002), (0.495, 0.505), (-1e-7, 1e-7), (0.99, 1.01)
    ):
        limits.append((ref * (1 + 22100 * a / (2430 * b)) + err * 22100 * a) * reg * 1000)
    return min(limits), max(limits)


def scenario(
    data,
    source,
    target,
    *,
    insert=0.30,
    seed=0.85136,
    led=0.35,
    fuse=200,
    grid=1,
    extra=20,
    eff=0.8,
    limit=None,
    contact=20,
    coils=True,
):
    # 20 mOhm added on the protected input as a warm-path contingency.
    # Hold the 24 V branch at its adverse demand or assigned current-limited start.
    analog = 0.026
    boost = limit or 24.96 * (analog + 24.96 / 9850.5) / (0.70 * FLOOR)
    divider = 0.00054 if "R22.1" in data["W"]["nets"]["REG5"][0]["ports"] else 0.00021
    if "INSERT5" in data["W"]["nets"]:
        divider += 0.00020
    vin = source
    for _ in range(20):
        current = target * (insert + divider) / (vin * eff) + 0.003
        row = dc.solve(
            data,
            "direct",
            contact,
            seed,
            led,
            insert,
            boost,
            analog,
            grid=grid,
            loss=5100 - source,
            fuse=fuse,
            regulated=(current, target),
            extra_path=extra,
            coils=coils,
        )
        v = row["local_mV"]
        if abs(vin - v["regulator"]) < 1e-7:
            break
        vin = v["regulator"]
    else:
        raise RuntimeError("Regulator input did not converge")
    # Explicit operating screens, separate from DC targets at the audio board.
    floor = dict(Seed=4250, VLED=4350, VCC=4350, F1_out=4770, boost=4450, latch=4500, regulator=4450)
    if "limiter" in v:
        floor.update(limiter=4500, uv_source=4500)
    if "run_feed" in v:
        floor["run_feed"] = 4500
    if "memory" in v:
        floor.update(memory=4500, window=4500, reference=4500, inhibit=4500, discharge=4500, invert=4500)
    if "supervisor" in v:
        floor.update(clock=4500, logic=4500, supervisor=4500, code=4500, sense=4500, flag=4500)
    if "comparator" in v:
        floor.update(comparator=4500, divider=4500, timer=4500)
    row.update(
        margin_mV=min(v[k] - lo for k, lo in floor.items()),
        input_mV=source,
        reg5_target_mV=target,
        regulator_A=current,
        regulator_loss_W=(current * vin - (insert + divider) * target) / 1000,
        boost_A=boost,
        insert_margin_mV=v["F1_out"] - 4770,
    )
    return row


def check(mesh=False):
    data = copper(mesh)
    low, high = feedback()
    cases = dict(
        low=scenario(data, 4845, low),
        high_load=scenario(data, 4845, high),
        coarse=scenario(data, 4845, low, grid=0),
        high_fuse=scenario(data, 4845, low, fuse=290),
        nominal=scenario(data, 5100, 0.5 * (1 + 22100 / 2430) * 1000, extra=0, eff=0.9, contact=10),
        light=scenario(data, 5355, high, seed=0.10, led=0, insert=0.01, extra=0, eff=0.7),
        black_start=scenario(data, 4845, high, led=0.03, limit=0.595, insert=0.158, coils=False),
        cold_boost=scenario(data, 4845, high, limit=0.595, insert=0.158, coils=False),
        overload=scenario(data, 4845, high, limit=0.595),
        below_range=scenario(data, 4750, low),
    )
    for name, r in cases.items():
        assert (r["margin_mV"] > 0) == (name != "below_range")
        assert max(r["local_mV"].values()) < 5500 and r["local_mV"]["F1_out"] < 5250
    assert abs(cases["low"]["insert_margin_mV"] - cases["coarse"]["insert_margin_mV"]) < 2
    # A screening floor based on a conservative 12% low threshold at 1.43k.
    # The eFuse table specifies other RILM values. Actual trip must be tested.
    breaker = 3334 / 1430 * 0.88 / 1.002
    assert (
        max(cases[n]["input_A"] for n in ["cold_boost", "low", "high_load"])
        < breaker
        < cases["overload"]["input_A"]
    )

    def rounded(value):
        if isinstance(value, dict):
            return {k: rounded(v) for k, v in value.items()}
        return round(float(value), 6)

    return rounded(
        dict(
            cases=cases,
            breaker_floor_A=breaker,
            feedback_low_mV=low,
            feedback_high_mV=high,
            nominal_REG5_mV=500 * (1 + 22100 / 2430),
            ff_pF=2.2e6 / 22100,
            timing=timing(),
        )
    )


def timing():
    # TPS2553 equations 1 and 3, with 1.5% for resistor tolerance plus drift.
    low = 25.230 / (49.9 * 1.015) ** 1.016
    high = 22.980 / (49.9 * 0.985) ** 0.94
    assert 0.465 < low < high < 0.595
    # Adverse HC132 thresholds and leakage assumptions from C14.
    fast, slow = 75000 * 0.99, 75000 * 1.01

    def limits(v):
        start = v - 1e-6 * (2 * 10100 + slow + 2222)
        floor = 0.18 + 1e-6 * (slow + 10100 + 2222)
        early = fast * 4.15e-6 * math.log((start + fast * 1e-6) / (0.55 * v + fast * 1e-6))
        late = slow * 5.17e-6 * math.log((v + floor - 0.18) / (0.20 * v - floor)) + 0.011
        return early, late

    early = min(limits(v)[0] for v in (4.5, 5.5))
    late = max(limits(v)[1] for v in (4.5, 5.5))
    charge = 0.5 * 320e-6 * 1.20 * 24.96**2 / (WATTS - 24.96 * (0.026 + 24.96 / 9850.5))
    assert charge < early < late
    return dict(
        estimated_limit_min_A=low,
        estimated_limit_max_A=high,
        boost_available_W=WATTS,
        energy_charge_ms=charge * 1e3,
        early_ms=early * 1e3,
        late_ms=late * 1e3,
        charge_margin_ms=(early - charge) * 1e3,
    )


if __name__ == "__main__":
    print(check()["timing"])
