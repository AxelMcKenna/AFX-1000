"""C38 loaded DC distribution and relay pickup sensitivity. mV, A, mOhm."""

import argparse
import hashlib
import itertools
import json
import math
import subprocess
from pathlib import Path

import c22_dc
import c35_ports
import c38_ports
import numpy as np
from c23_power import LIMIT_HIGH, LIMIT_LOW
from c33_fault import DIVIDER

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c38"
COPPER = ROOT / "copper.json"
# At the full insert current, independently stress each winding at its cold allocation.
# Even when off, retain the 25 mA electronics budget and 0.5 mA for U39.
PROFILES = {
    "dry": (0, 0, 0.0255),
    "bypass_relay": (0.039, 0, 0.0645),
    "gain_pair": (0, 0.0275, 0.0805),
    "all_on": (0.039, 0.0275, 0.125),
}
PICKUP = {"K1": 3750, "K2": 4000, "K3": 4000}


def fingerprint(root=ROOT):
    return hashlib.sha256((root / "audio/insert.kicad_pcb").read_bytes()).hexdigest()


def extract(root=ROOT, ports=c38_ports, option="--c38"):
    digest = fingerprint(root)
    nets = {}
    for key in ports.NETS:
        nets[key[2:]] = [
            json.loads(
                subprocess.check_output(["/usr/bin/python3", BASE / "c21_mesh.py", option, key, str(p)])
            )
            for p in ((8, 10) if key == "A.GND" else (20, 22))
        ]
    assert fingerprint(root) == digest
    return dict(sha256=digest, nets=nets)


def inputs(mesh, root=ROOT, spec=c38_ports, option="--c38"):
    db = json.loads((root / "copper.json").read_text())
    if mesh:
        assert db == extract(root, spec, option)
    assert db["sha256"] == fingerprint(root)
    assert set(db["nets"]) == {n[2:] for n in spec.NETS}
    for name, entries in db["nets"].items():
        ports = spec.NETS["A." + name].split()
        for r, pitch in zip(entries, (8, 10) if name == "GND" else (20, 22), strict=True):
            z = np.array(r["mOhm"])
            assert r["pitch"] == pitch and r["ports"] == ports
            assert z.shape == (len(ports) - 1,) * 2 and np.allclose(z, z.T)
            assert min(np.linalg.eigvalsh(z)) > 0 and z.min() >= 0
    data = c22_dc.copper(False, root=BASE / "c37", nets=c35_ports.NETS)
    data["A"] = db
    data["W"].update(
        ov_pair_ohm=DIVIDER,
        reference_A=0.000366,
        divider_A=0.000172,
        divider_fraction=6190 / 14640,
        shunt_mOhm=41.5,
    )
    return data


def loads(profile, windings=None):
    k1, gain, total = PROFILES[profile]
    k2 = k3 = gain
    if windings is not None:
        k1, k2, k3 = windings
        total = 0.0255 + sum(windings)
        assert 0 < total <= 0.125
    # Include divider loads, U27 and the diode. Place all other draw at the dual op amp.
    other = total - k1 - k2 - k3 - 0.0005 - 0.0015 - 0.0006 - 0.0011
    supply = {
        "K1.1": k1,
        "K2.1": k2,
        "K3.1": k3,
        "U28.8": other,
        "U27.6": 0.0015,
        "U27.3": 0,
        "R500.1": 0.0006,
        "R57.1": 0.0011,
        "D410.1": 0,
        "D412.1": 0,
        "C500.1": 0,
    }
    returns = {
        "Q1.2": k1,
        "Q2.2": k2 + k3,
        "U28.4": other,
        "U27.2": 0.0015,
        "U39.2": 0.0005,
        "R501.2": 0.0006,
        "R58.2": 0.0011,
    }
    assert other > 0 and math.isclose(sum(supply.values()) + returns["U39.2"], total)
    assert math.isclose(sum(returns.values()), total)
    return total, supply, returns


def solve(data, profile, source, target, fuse, grid, contact, extra, limit, driver=100, windings=None):
    total, supply, returns = loads(profile, windings)
    data["A"]["insert_returns_A"] = returns
    row = c22_dc.scenario(
        data, source, target, insert=total, fuse=fuse, grid=grid, contact=contact, extra=extra, limit=limit
    )
    ground = row["insert_ground_mV"]
    assert ground["J_PWR1.2"] == 0 and row["margin_mV"] > 0

    def drop(net, draw):
        r = data["A"]["nets"][net][grid]
        pins = r["ports"][1:]
        assert draw.keys() == set(pins)
        values = np.array(r["mOhm"]) @ np.array([draw[p] for p in pins])
        return dict(zip(pins, values, strict=True))

    f1 = row["local_mV"]["F1_out"]
    entry = f1 - drop("FUSED5", {"U39.1": total})["U39.1"]
    feed = drop("+5V", supply)
    low = drop("COIL_LOW", {"K1.16": returns["Q1.2"]}) | drop(
        "GAIN_LOW", {"K2.8": supply["K2.1"], "K3.8": supply["K3.1"]}
    )
    # Report all downstream readings before the assumed diode loss. At fixed
    # current the diode shifts every one of them by the same amount.
    downstream = {
        "U39_out": entry,
        "U28": entry - feed["U28.8"] - ground["U28.4"],
        "U27": entry - feed["U27.6"] - ground["U27.2"],
        "U27_manual": entry - feed["U27.3"] - ground["U27.2"],
        "sense_feed": entry - feed["R57.1"] - ground["R58.2"],
    }
    for k, q, pad in (("K1", "Q1.2", "16"), ("K2", "Q2.2", "8"), ("K3", "Q2.2", "8")):
        if supply[k + ".1"] > 0:
            downstream[k] = entry - feed[k + ".1"] - low[k + "." + pad] - driver * returns[q] - ground[q]
    return dict(
        f1=f1,
        downstream=downstream,
        total=total,
        worst_ground=max(map(abs, ground.values())),
        wire_in_mV=entry - ground["U39.2"],
    )


def warm(data, case, temp, hot, loss):
    """Hold one or all windings hot, others cold. Solve DC V/R to within 1 nA."""
    # Temperature scaling is an engineering approximation. Use resistance in mOhm.
    ohms = [
        nom * 900 * (1 + 0.004 * ((temp if relay in hot else 0) - 23))
        for relay, nom in zip(PICKUP, (166.7, 237, 237), strict=True)
    ]
    current = np.array([0.039, 0.0275, 0.0275])
    for _ in range(12):
        row = solve(data, *case, windings=current)
        v = np.array([row["downstream"][relay] - loss for relay in PICKUP])
        error = v / ohms - current
        if max(abs(error)) < 1e-9:
            return dict(
                total_mA=round(row["total"] * 1000, 3),
                coil_mV=[round(float(x), 3) for x in v],
                min_over_pickup_mV=round(
                    min(
                        v[i] - PICKUP[relay] * (1 + 0.004 * (temp - 23))
                        for i, relay in enumerate(PICKUP)
                        if relay in hot
                    ),
                    3,
                ),
            )
        current += error
    raise RuntimeError("Winding current did not converge")


def study(mesh=False):
    data = inputs(mesh)
    low, high = c22_dc.feedback()
    grid = itertools.product(
        PROFILES,
        (4845, 5100, 5355),
        (low, high),
        (100, 200, 290),
        (0, 1),
        (10, 20),
        (0, 20),
        (None, LIMIT_LOW, LIMIT_HIGH),
    )
    records = {case: solve(data, *case) for case in grid}
    assert len(records) == 1728
    deviation = 0
    for case, r in records.items():
        other = records[(*case[:4], 1 - case[4], *case[5:])]
        deviation = max(deviation, max(abs(y - other["downstream"][k]) for k, y in r["downstream"].items()))
        # Only the downstream rail moves when F1 changes in this fixed-current model.
        rf = records[(*case[:3], 100, *case[4:])]
        assert math.isclose(rf["f1"] - r["f1"], (case[3] - 100) * r["total"], abs_tol=1e-6)
        assert r["wire_in_mV"] < 5250 and max(r["downstream"].values()) < 5250
    assert deviation < 1
    floors = {}
    for profile, fuse in itertools.product(PROFILES, (100, 200, 290)):
        sample = [r for c, r in records.items() if c[0] == profile and c[3] == fuse]
        assert len(sample) == 144
        v = {
            k: round(min(float(r["downstream"][k]) for r in sample) - 50, 4)
            for k in sample[0]["downstream"]
        }
        assert v["U39_out"] > 4770 and min(v.values()) > 4750
        floors[f"{profile}_{fuse}"] = {"F1": round(float(min(r["f1"] for r in sample)), 4), **v}
    floor = floors["all_on_290"]
    # Sensitivities at the same load. No guarantee of the actual 5 V I-V curve.
    budget = min(floor["U39_out"] - 4770, floor["U28"] - 4750, floor["U27"] - 4750) + 50
    assert 75 < budget < 80
    thresholds = {}
    for drop in (20, 50, 75, 80):
        v = {k: floor[k] + 50 - drop for k in PICKUP}
        thresholds[str(drop)] = dict(
            output_margin_mV=round(budget - drop, 4),
            coil_temperature_intercepts_C={
                k: round(23 + (v[k] / PICKUP[k] - 1) / 0.004, 2) for k in PICKUP
            },
            gain_margin_at_70C_mV=round(min(v["K2"], v["K3"]) - 4000 * (1 + 0.004 * 47), 4),
        )
    # Check whether holding the fixed cold current could be hiding significant
    # recovery of supply voltage. Use the limiting fixed-current case per grid.
    thermal = {}
    for g in (0, 1):
        worst = min(
            (c for c in records if c[0] == "all_on" and c[4] == g),
            key=lambda c: records[c]["downstream"]["K3"],
        )
        assert worst[2] == low and worst[3] == 290
        thermal[str(g)] = dict(
            corner=list(worst),
            points={
                f"{temp}C_{key}": warm(data, worst, temp, hot, 50)
                for key, hot in (("all", set(PICKUP)), *((k, {k}) for k in PICKUP))
                for temp in (23, 50, 65, 70, 75, 80)
            },
        )
    for g in thermal.values():
        assert g["points"]["70C_K3"]["min_over_pickup_mV"] > 0
        assert g["points"]["80C_K3"]["min_over_pickup_mV"] < 0
    return dict(
        cases=len(records),
        driver_mOhm=100,
        assumed_diode_mV=50,
        max_paired_grid_difference_mV=round(float(deviation), 4),
        max_local_ground_offset_mV=round(max(r["worst_ground"] for r in records.values()), 4),
        max_diode_before_screen_mV=round(budget, 4),
        minimum_mV=floors,
        loss_sensitivity=thresholds,
        coupled_windings=thermal,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    if args.extract:
        COPPER.write_text(json.dumps(extract(), indent=2, sort_keys=True) + "\n")
    print(json.dumps(study(), indent=2))
