"""Steady-state supply and relay checks on the C46-M1 and C45B layouts."""

import hashlib
import itertools
import json
import math
import subprocess
from pathlib import Path

import c22_dc
import c46_ports as ports
import numpy as np
from c23_power import LIMIT_HIGH, LIMIT_LOW
from c33_fault import DIVIDER
from c37_shop import table
from c45.screen import MEASURES

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c46"
COPPER = ROOT / "copper.json"


def identity(board, layout=ports):
    return hashlib.sha256((BASE / (layout.BOARDS[board] + ".kicad_pcb")).read_bytes()).hexdigest()


def pitches(net):
    return (8, 10) if net == "GND" else (20, 22)


def extract(layout=ports, flag="--c46"):
    data = {k: dict(sha256=identity(k, layout), nets={}) for k in layout.BOARDS}
    for key in layout.NETS:
        k, n = key.split(".")
        print(key, flush=True)
        data[k]["nets"][n] = [
            json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c21_mesh.py", flag, key, str(p)]))
            for p in pitches(n)
        ]
    assert all(identity(k, layout) == r["sha256"] for k, r in data.items())
    return data


# Volts, milliamps and ohms for the component budgets. The distributed
# solver uses mV, A and milliohms. The coil factor is a sensitivity model.
def factor(temp):
    return 1 + 0.004 * (temp - 23)


K1_LOW = 166.7 * 0.9
K3_LOW = 180 * 0.9
BALLAST = 82
K1_MAX = 5250 / (K1_LOW * factor(0))
K3_MAX = 5250 / (K3_LOW * factor(0) + BALLAST * 0.98)
OTHER = MEASURES["electronics_mA"][1]
RUN = MEASURES["running_mA"][1]
# The two high-impedance monitor inputs each have a +/-2 uA allowance.
DIV = 5250 / (8000 * 0.998) + 0.002
ENTRY = 5250 / (1500 * 0.998)
LOCAL = 5250 / (2670 * 0.998)
PASSIVE = ENTRY + LOCAL + 2 * DIV
PROFILES = {"dry": (0, 0), "main": (K1_MAX, 0), "send_dry": (0, K3_MAX), "send": (K1_MAX, K3_MAX)}


def circuits(root=ROOT, layout=ports):
    data = json.loads((root / "copper.json").read_text())
    assert set(data) == set(layout.BOARDS)
    for key, b in data.items():
        assert identity(key, layout) == b["sha256"]
        assert set(b["nets"]) == {n[2:] for n in layout.NETS if n.startswith(key + ".")}
        for n, meshes in b["nets"].items():
            for p, r in zip(pitches(n), meshes, strict=True):
                assert r["pitch"] == p and r["ports"] == layout.NETS[key + "." + n].split()
                z = np.array(r["mOhm"])
                assert z.shape == (len(r["ports"]) - 1,) * 2
                assert np.allclose(z, z.T) and min(np.linalg.eigvalsh(z)) > 0
    data["P"] = json.loads((BASE / "c21/copper.json").read_text())["N"]
    assert (
        data["P"]["sha256"]
        == hashlib.sha256((BASE / "c21/controller/panel.kicad_pcb").read_bytes()).hexdigest()
    )
    data["W"].update(
        ov_pair_ohm=DIVIDER,
        reference_A=0.000366,
        divider_A=0.000120,
        divider_fraction=8450 / 21050,
        shunt_mOhm=41.5,
    )
    return data


def solve(data, case, k1, k3, other=OTHER, led=0.35):
    source, target, contact, extra, fuse, limit, grid, endpoint = case
    # Allocate all unused current in turn to representative physical paths.
    # These are drop stress cases, not quiescent-current specifications.
    residual = other - PASSIVE
    assert residual > 0
    diode, supervisor, clamp, reservoir = [
        residual if endpoint == n else 0.0 for n in ("U39", "U27", "D2", "C500")
    ]
    supply = {
        "K1.1": k1,
        "K3.1": k3,
        "U27.6": supervisor,
        "U27.3": 0,
        "R57.1": DIV,
        "R500.1": LOCAL,
        "D2.1": clamp,
        "C500.1": reservoir,
    }
    entry = {"U39.1": sum(supply.values()) + diode, "R60.1": DIV, "R542.1": ENTRY}
    returns = {
        "Q1.2": k1,
        "Q2.2": k3 + clamp,
        "U39.2": diode,
        "U27.2": supervisor,
        "R58.2": DIV,
        "R501.2": DIV,
        "R542.2": ENTRY,
        "R500.2": LOCAL,
        "C500.2": reservoir,
    }
    total = k1 + k3 + other
    assert math.isclose(sum(returns.values()), total) and math.isclose(sum(entry.values()), total)
    data["A"]["insert_returns_A"] = {p: i / 1000 for p, i in returns.items()}
    result = c22_dc.scenario(
        data,
        source,
        target,
        insert=total / 1000,
        led=led,
        fuse=fuse,
        grid=grid,
        contact=contact,
        extra=extra,
        limit=limit,
    )
    ground = result["insert_ground_mV"]
    assert ground["J_PWR1.2"] == 0

    def drops(net, currents):
        mesh = data["A"]["nets"][net][grid]
        pins = mesh["ports"][1:]
        assert set(pins) == currents.keys()
        return dict(
            zip(pins, np.array(mesh["mOhm"]) @ np.array([currents[p] / 1000 for p in pins]), strict=True)
        )

    before = result["local_mV"]["F1_out"] - drops("FUSED5", entry)["U39.1"]
    downstream = before - 50
    loss = drops("+5V", supply)
    # Hot 100 mOhm per driver. K3 voltage here includes the series resistor.
    bypass = drops("COIL_LOW", {"K1.16": k1})["K1.16"]
    if "BALLAST_A" in data["A"]["nets"]:
        # Upper bound on copper loss regardless of current sharing. For each
        # complete branch evaluate both endpoints of the current split. The
        # resistive network is linear, so all intermediate splits are bounded.
        gain = 0.0
        for ia, ib in ((k3, 0), (0, k3)):
            out = drops("GAIN_LOW", {"R543.2": ia, "R545.2": ib, "D2.2": clamp})
            top = drops("K3_RETURN", {"R541.1": ia, "R544.1": ib})
            gain = max(
                gain,
                top["R541.1"] + drops("BALLAST_A", {"R543.1": ia})["R543.1"] + out["R543.2"],
                top["R544.1"] + drops("BALLAST_B", {"R545.1": ib})["R545.1"] + out["R545.2"],
            )
    else:
        gain = drops("GAIN_LOW", {"R541.2": k3, "D2.2": clamp})["R541.2"]
        gain += drops("K3_RETURN", {"K3.8": k3})["K3.8"]
    return dict(
        current_mA=total,
        source_margin_mV=result["margin_mV"],
        entry_mV=before - ground["U39.2"],
        U39_mV=downstream - ground["U39.2"],
        U27_mV=downstream - loss["U27.6"] - ground["U27.2"],
        K3_feed_mV=downstream - loss["K3.1"] - ground["Q2.2"],
        K1_mV=downstream - loss["K1.1"] - ground["Q1.2"] - bypass - k1 * 0.1,
        series_mV=downstream - loss["K3.1"] - ground["Q2.2"] - gain - (k3 + clamp) * 0.1,
        audio_return_mA=result["audio_return_mA"],
        ground_mV=result["audio_ground_mV"],
    )


def cases():
    return itertools.product(
        (4845, 5100, 5355),
        c22_dc.feedback(),
        (10, 20),
        (0, 20),
        (100, 290),
        (None, LIMIT_LOW, LIMIT_HIGH),
        (0, 1),
        ("U39", "U27", "D2", "C500"),
    )


def coupled(data, case, t1, t3):
    r1 = K1_LOW * factor(t1)
    r3 = K3_LOW * factor(t3)
    k1, k3 = K1_MAX, K3_MAX
    for _ in range(12):
        row = solve(data, case, k1, k3)
        n1, n3 = row["K1_mV"] / r1, row["series_mV"] / (r3 + BALLAST * 1.02)
        if max(abs(n1 - k1), abs(n3 - k3)) < 1e-7:
            return dict(
                K1_C=t1,
                K3_C=t3,
                current_mA=round(row["current_mA"], 3),
                K1_mV=round(r1 * n1, 3),
                K3_mV=round(r3 * n3, 3),
                K1_margin_mV=round(r1 * n1 - 3750 * factor(t1), 3),
                K3_margin_mV=round(r3 * n3 - 2550 * factor(t3), 3),
            )
        k1, k3 = n1, n3
    raise ValueError("No DC convergence")


def check(save=False, root=ROOT, layout=ports, *, panel=None, output=None):
    data = circuits(root, layout)
    if panel is not None:
        data["P"] = panel
    output = output or root
    # Tie the current budget to the actual sources. No 24 V or panel load
    # belongs in the 5 V insert envelope.
    parts = json.loads((root / "audio/components.json").read_text())
    terminals = {p["ref"] + "." + pin["number"]: pin["net"] for p in parts for pin in p["pins"]}
    for n in ("VIN5", "FUSED5", "+5V"):
        expected = set(layout.NETS["A." + n].split())
        if n == "+5V":
            expected.update({"C501.1", "C30.1"})
        if n == "FUSED5":
            expected.add("C504.1")
        assert {p for p, net in terminals.items() if net == n} == expected, n
    assert OTHER == 25.5 and RUN == 95 and PASSIVE < OTHER
    limits = []
    pickup = []
    delta = 0
    ground_delta = 0
    voltage_keys = ("U39_mV", "U27_mV", "K3_feed_mV", "K1_mV", "series_mV")
    for state, (one, three) in PROFILES.items():
        records = {c: solve(data, c, one, three) for c in cases()}
        assert len(records) == 1152
        for c, row in records.items():
            assert row["source_margin_mV"] > 0 and row["entry_mV"] < 5250
            assert row["U39_mV"] >= 4770 and min(row[k] for k in voltage_keys) > 4750
            partner = records[(*c[:6], 1 - c[6], c[7])]
            delta = max(delta, *(abs(row[k] - partner[k]) for k in voltage_keys))
            ground_delta = max(ground_delta, abs(row["ground_mV"] - partner["ground_mV"]))

        def low(k):
            return round(min(row[k] for row in records.values()), 3)

        def high(k):
            return round(max(row[k] for row in records.values()), 3)

        limits.append(
            dict(
                state=state,
                K1_on=int(one > 0),
                K3_on=int(three > 0),
                total_mA=round(OTHER + one + three, 4),
                remaining_mA=round(RUN - OTHER - one - three, 4),
                U39_min_mV=low("U39_mV"),
                U27_min_mV=low("U27_mV"),
                K3_feed_min_mV=low("K3_feed_mV"),
                K1_min_mV=low("K1_mV") if one else "",
                K3_series_min_mV=low("series_mV") if three else "",
                max_entry_mV=high("entry_mV"),
                min_J5_mA=low("audio_return_mA"),
                max_J5_mA=high("audio_return_mA"),
                min_ground_mV=low("ground_mV"),
                max_ground_mV=high("ground_mV"),
            )
        )
        if state != "send":
            continue
        for grid, relay in itertools.product((0, 1), ("K1", "K3")):
            key = "K1_mV" if relay == "K1" else "series_mV"
            worst = min((c for c in records if c[6] == grid), key=lambda c: records[c][key])
            for t in (0, 23, 50, 65, 70, 75, 80, 85):
                temps = [(t, t)]
                if t:
                    temps.append((t, 0) if relay == "K1" else (0, t))
                for a, b in temps:
                    row = coupled(data, worst, a, b)
                    assert min(row["K1_margin_mV"], row["K3_margin_mV"]) > 0
                    pickup.append(
                        dict(
                            selected_by=relay,
                            grid=grid,
                            source_mV=worst[0],
                            reg_mV=round(worst[1], 3),
                            contact_mOhm=worst[2],
                            extra_mOhm=worst[3],
                            fuse_mOhm=worst[4],
                            boost_limit_A=worst[5] or "running",
                            residual_at=worst[7],
                            **row,
                        )
                    )
    assert len(pickup) == 60
    table(output / "current.csv", limits, save)
    table(output / "hot.csv", pickup, save)
    display = []
    for grid in (0, 1):
        c = (5100, sum(c22_dc.feedback()) / 2, 20, 20, 290, None, grid, "U27")
        for state, (one, three) in PROFILES.items():
            dim, bright = (solve(data, c, one, three, led=led) for led in (0.11, 0.35))
            display.append(
                dict(
                    state=state,
                    grid=grid,
                    dim_mV=round(dim["ground_mV"], 4),
                    bright_mV=round(bright["ground_mV"], 4),
                    shift_mV=round(bright["ground_mV"] - dim["ground_mV"], 4),
                    dim_return_mA=round(dim["audio_return_mA"], 3),
                    bright_return_mA=round(bright["audio_return_mA"], 3),
                )
            )
    table(output / "display.csv", display, save)
    return dict(
        cases=1152 * len(PROFILES),
        passive_mA=round(PASSIVE, 4),
        residual_within_screen_mA=round(OTHER - PASSIVE, 4),
        K1_max_mA=round(K1_MAX, 4),
        K3_max_mA=round(K3_MAX, 4),
        remaining_mA=limits[-1]["remaining_mA"],
        max_grid_difference_supply_mV=round(delta, 4),
        max_grid_difference_ground_mV=round(ground_delta, 4),
        minimum_K1_margin_mV=min(r["K1_margin_mV"] for r in pickup),
        minimum_K3_margin_mV=min(r["K3_margin_mV"] for r in pickup),
        worst_display_shift_mV=max(r["shift_mV"] for r in display),
    )


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mesh", action="store_true")
    p.add_argument("--save", action="store_true")
    args = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if args.mesh:
        db = extract()
        if args.save:
            COPPER.write_text(json.dumps(db, sort_keys=True, indent=2) + "\n")
        assert db == json.loads(COPPER.read_text())
    print(check(args.save))
