"""C39 DC distribution at the actual winding pins. V in mV, I in A, R in mOhm."""

import argparse
import itertools
import json

import c22_dc
import c38_dc as dc
import c39_ports
import numpy as np
from c39_design import ROOT

R_MIN, R_MAX = 82 * 0.98, 82 * 1.02
LOW = [166.7 * 0.9, 180 * 0.9, 180 * 0.9]
PICKUP = [3750, 2550, 2550]


def factor(t):
    return 1 + 0.004 * (t - 23)


def circuits(mesh):
    data = dc.inputs(mesh, ROOT, c39_ports, "--c39")
    nets = data["A"]["nets"]
    # Reduce the copper ONLY to a two-port referenced to Q2.3. Each private
    # return adds self resistance. Keep the actual series parts in the V/R solve.
    for g, common in enumerate(nets["GAIN_LOW"]):
        for i, key in enumerate(("K2", "K3")):
            branch = nets[key + "_RETURN"][g]
            assert common["ports"][i + 1] == f"R{540 + i}.2"
            assert branch["ports"] == [f"R{540 + i}.1", key + ".8"]
            common["mOhm"][i][i] += branch["mOhm"][0][0]
            common["ports"][i + 1] = key + ".8"
    return data


def coupled(data, case, temps):
    r = np.array([1000 * x * factor(t) for x, t in zip(LOW, temps, strict=True)])
    ballast = np.array([0, 1000 * R_MAX, 1000 * R_MAX])
    current = np.array([0.039, 0.024, 0.024])
    for _ in range(12):
        branch = dc.solve(data, *case, windings=current)
        volts = np.array([branch["downstream"][k] - 50 for k in ("K1", "K2", "K3")])
        new = volts / (r + ballast)
        if max(abs(new - current)) < 1e-9:
            coil = r * new
            return dict(
                total_mA=round(branch["total"] * 1000, 3),
                coil_mV=[round(float(v), 3) for v in coil],
                margin_mV=[
                    round(float(v - m * factor(t)), 3) for v, m, t in zip(coil, PICKUP, temps, strict=True)
                ],
            )
        current = new
    raise RuntimeError("Coil current convergence")


def study(mesh=False):
    data = circuits(mesh)
    # Leave the C38 load envelope intact for like-for-like copper stress.
    cases = itertools.product(
        dc.PROFILES,
        (4845, 5100, 5355),
        c22_dc.feedback(),
        (100, 200, 290),
        (0, 1),
        (10, 20),
        (0, 20),
        (None, dc.LIMIT_LOW, dc.LIMIT_HIGH),
    )
    records = {case: dc.solve(data, *case) for case in cases}
    assert len(records) == 1728
    difference = 0
    for case, row in records.items():
        other = records[(*case[:4], 1 - case[4], *case[5:])]
        difference = max(
            difference, max(abs(other["downstream"][k] - v) for k, v in row["downstream"].items())
        )
        assert row["wire_in_mV"] < 5250 and max(row["downstream"].values()) < 5250
    assert difference < 1
    floors = {
        k: min(r["downstream"][k] for r in records.values() if k in r["downstream"]) - 50
        for k in ("U39_out", "U27", "U28", "K1", "K2", "K3")
    }
    assert floors["U39_out"] >= 4770 and min(floors.values()) > 4750
    # Do not infer winding voltage by subtracting an arbitrary fixed-current
    # drop. Use the worst divider at each temperature and a separate branch floor.
    bounded = {}
    thermal = {}
    for t in (0, 23, 50, 65, 70, 75, 80, 85):
        r = LOW[1] * factor(t)
        pin = min(floors["K2"], floors["K3"]) * r / (r + R_MAX)
        bounded[str(t)] = dict(
            min_gain_mV=round(pin, 3),
            gain_margin_mV=round(pin - 2550 * factor(t), 3),
            k1_margin_mV=round(floors["K1"] - 3750 * factor(t), 3),
        )
    assert min(v["gain_margin_mV"] for v in bounded.values()) > 100
    for grid in (0, 1):
        # Lowest branch case per grid, same low resistance at 23 C. With both
        # coils driven, allow different winding temperatures across the board.
        worst = min(
            (c for c in records if c[0] == "all_on" and c[4] == grid),
            key=lambda c: min(records[c]["downstream"][k] for k in ("K2", "K3")),
        )
        pts = {}
        for t in (23, 50, 65, 70, 75, 80, 85):
            for state, temps in [("all", [t] * 3), ("K2", [0, t, 0]), ("K3", [0, 0, t])]:
                pt = coupled(data, worst, temps)
                assert min(pt["margin_mV"]) > 0
                pts[f"{t}C_{state}"] = pt
        thermal[str(grid)] = dict(corner=list(worst), points=pts)
    k1 = 5250 / (LOW[0] * factor(0))
    gain = 5250 / (LOW[1] * factor(0) + R_MIN)
    high = 1.1 * 180 * factor(85)
    fault = 5250 / R_MIN
    max_gain_power = gain**2 * LOW[1] * factor(0) / 1000
    current = 25.5 + k1 + 2 * gain
    assert k1 < 39 and gain < 24 and current < 111 and max_gain_power < 80
    assert R_MAX < LOW[1] * factor(0)
    # For Rcoil > Rseries, coil dissipation decreases with Rcoil and ballast
    # dissipation increases with Rseries. A shorted coil has a different bound.
    resistor = 5250**2 * R_MAX / (LOW[1] * factor(0) + R_MAX) ** 2 / 1000
    assert fault * 5.25 < 375 and current + fault - gain < 172 < current + 2 * (fault - gain)
    return dict(
        cases=len(records),
        assumed_diode_mV=50,
        driver_mOhm=100,
        max_grid_difference_mV=round(difference, 4),
        minimum_branch_mV={k: round(v, 4) for k, v in floors.items()},
        divider_screen=bounded,
        coupled=thermal,
        max_gain_terminal_mV=round(5250 * high / (high + R_MIN), 3),
        upper_mA=dict(
            bypass=round(k1, 3),
            gain_each=round(gain, 3),
            running=round(current, 3),
            one_coil_short=round(current + fault - gain, 3),
            two_coils_short=round(current + 2 * (fault - gain), 3),
        ),
        upper_mW=dict(
            gain_coil=round(max_gain_power, 3),
            ballast=round(resistor, 3),
            ballast_with_coil_short=round(fault * 5.25, 3),
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--extract", action="store_true")
    if not __debug__:
        p.error("Enable assertions")
    if p.parse_args().extract:
        (ROOT / "copper.json").write_text(
            json.dumps(dc.extract(ROOT, c39_ports, "--c39"), indent=2, sort_keys=True) + "\n"
        )
    print(json.dumps(study(), indent=2))
