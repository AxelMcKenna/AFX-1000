"""Resistive cable and board comparison. Units are A, mV, mm and milliohms."""

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent / "c21"
# Warm copper including a stranding allowance. Verify the finished leads.
MOHM_PER_M = {22: 60, 24: 96, 26: 154}
# Length, AWG, number of mated pairs per conductor. Terminations add 2 mOhm each.
HARNESS = {
    "reference": {
        "J4": (200, 24, 2),
        "J5": (200, 26, 1),
        "J6": (200, 26, 1),
        "J3": (250, 26, 1),
        "J24": (250, 26, 1),
    },
    "heavy": {
        "J4": (170, 22, 2),
        "J5": (150, 24, 1),
        "J6": (200, 24, 1),
        "J3": (250, 24, 1),
        "J24": (250, 24, 1),
    },
    "direct": {
        "J4": (170, 22, 1),
        "J5": (150, 24, 1),
        "J6": (200, 24, 1),
        "J3": (250, 24, 1),
        "J24": (250, 24, 1),
    },
}


def resistance(row, contact):
    length, awg, mates = row
    return length * MOHM_PER_M[awg] / 1000 + contact * mates + 4


def solve(
    data,
    variant,
    contact,
    seed,
    led,
    insert,
    boost,
    analog,
    *,
    grid=1,
    seed_ground=15,
    fuse=200,
    loss=0,
    regulated=None,
    extra_path=0,
    coils=True,
):
    # One entry per board port. 1 A in a milliohm gives 1 mV.
    def network(board, net):
        block = data[board]["nets"][net][grid]
        return block["ports"], np.array(block["mOhm"])

    def feed(board, net, loads):
        ports, z = network(board, net)
        assert set(ports[1:]) == set(loads)
        return dict(zip(ports[1:], z @ np.array([loads[k] for k in ports[1:]])))

    def shared(board, net, n):
        # Equal pin currents. Average terminal drop is dissipated power divided by current.
        _, z = network(board, net)
        assert len(z) == n
        return z.mean()

    # Optional regulated insert branch. Input current differs from the load.
    branch_input, regulated_mV = regulated if regulated is not None else (insert, None)
    logic = 0.002 if regulated is not None else 0
    # C24 adds 50 uA each for the comparator and its reference ladder.
    pins = network("W", "STAR5")[0]
    comparator = "C11.1" in pins
    # C25. Separate max allocations (including a 10k FAULT pull-down path).
    monitor = {}
    if "U7.6" in pins:
        monitor = {
            "clock": ("U5.5", "U5.2", 0.0003),
            "logic": ("U6.5", "U6.2", 0.0001),
            "supervisor": ("U7.6", "U7.2", 0.0001),
            "code": ("R19.1", "R20.2", 0.00004),
            "sense": ("R14.1", "R21.2", 0.00006),
            "flag": ("R9.1", "U2.2", 0.0006),
        }
    # C26 draws from ahead of the main eFuse. Model each protection IC and
    # the two new REG5 dividers separately, with the READY pull-up sinking.
    retained = {}
    sense = {}
    if "U8.14" in network("W", "PROTECTED")[0]:
        retained = {
            "memory": ("U8.14", "U8.7", 0.00010),
            "window": ("U9.8", "U9.4", 0.00015),
            "reference": ("U10.4", "U10.1", 0.00015),
            "inhibit": ("U11.5", "U11.3", 0.00005),
            "discharge": ("U12.5", "U12.3", 0.00010),
            "invert": ("U13.5", "U13.3", 0.00005),
        }
        monitor["supervisor"] = ("U7.6", "U7.2", 0.0006)
        if "U13.2" in network("W", "GND")[0]:
            # C27 dual inverter. Include a provisional slow-transition current budget.
            retained["invert"] = ("U13.5", "U13.2", 0.002)
        if "U14.1" in network("W", "GND")[0]:
            # C28. Model a full charging allowance from the switch input.
            retained["run_feed"] = ("SW1.1", "U14.1", 0.001)
        elif "U14.6" in network("W", "PROTECTED")[0]:
            # C51. Retain the switch budget and allow 0.1 mA for the powered G18 and pull-up.
            retained["run_feed"] = ("SW1.1", "U12.3", 0.001)
            retained["deadline"] = ("U14.6", "U14.2", 0.0001)
        sense = {"R22.1": 0.00030, "R24.1": 0.00003}
    averaged = "LIMITED5" in data["W"]["nets"]
    if averaged:
        # C35. Include the amplifier, comparator and reference divider.
        retained["amplifier"] = ("U16.3", "U16.2", 0.00020)
        retained["overload"] = ("U17.5", "U17.2", 0.00010)
        retained["reference"] = ("U10.4", "U10.1", data["W"].get("reference_A", 0.00018))
    if "U18.5" in network("W", "PROTECTED")[0]:
        # C53. Stress the enable comparator and the VANA network separately.
        retained["start"] = ("U18.5", "U18.2", 0.00010)
        monitor["enable"] = ("R16.1", "R44.2", 0.00015)
    if "U19.3" in network("W", "PROTECTED")[0]:
        # C54 BIAS is ahead of U1. The load current still flows through U1.
        retained["seed_bias"] = ("U19.3", "U19.5", 0.00025)
    switched = "INSERT5" in data["W"]["nets"]
    if switched:
        # C29. Allow 200 uA at U15 including ILIM and the tied enable.
        sense["U15.2"] = 0.00020
    total = seed + led + branch_input + boost + logic + (0.0001 if comparator else 0)
    total += sum(current for _, _, current in monitor.values())
    before_switch = sum(current for _, _, current in retained.values())
    total += before_switch
    link = {name: resistance(row, contact) for name, row in HARNESS[variant].items()}
    # Keep separate conductor resistances for staggered power leads.
    lengths = data["P"].get("J4_mm")
    if lengths is not None:
        assert variant == "direct" and len(lengths) == 4 and all(n > 0 for n in lengths)
        for i, n in enumerate(lengths, 1):
            link[f"J4.{i}"] = resistance((n, 22, 1), contact)
    else:
        link.update({f"J4.{i}": link["J4"] for i in range(1, 5)})
    # Reduce each board's grounded impedance matrix to a floating terminal
    # admittance, then stamp the six cable returns and the module ground tie.
    names = []
    blocks = []
    for board in "WPA":
        ports, z = network(board, "GND")
        a = np.column_stack((-np.ones(len(z)), np.eye(len(z))))
        blocks.append(a.T @ np.linalg.solve(z, a))
        names.extend(board + "." + p for p in ports)
    assert names[0] == "W.J1.A12"
    g = np.zeros((len(names), len(names)))
    first = 0
    for block in blocks:
        stop = first + len(block)
        g[first:stop, first:stop] = block
        first = stop

    def connect(p, q, r):
        i, j = names.index(p), names.index(q)
        g[i, i] += 1 / r
        g[j, j] += 1 / r
        g[i, j] -= 1 / r
        g[j, i] -= 1 / r

    edges = [
        ("P.J4.2", "W.J4.2", "J4.2"),
        ("P.J4.4", "W.J4.4", "J4.4"),
        ("P.J5.5", "A.J_AUD1.5", "J5"),
        ("P.J6.6", "A.J_BP2.6", "J6"),
        ("A.J_PWR1.2", "W.J3.2", "J3"),
        ("A.J24.2", "W.J24.3", "J24"),
    ]
    for p, q, line in edges:
        connect(p, q, link[line])
    connect("P.A1.20", "P.A1.40", seed_ground)
    inj = {
        "W.J1.A12": -total / 2,
        "W.J1.B12": -total / 2,
        "P.A1.40": seed,
        "P.U1.41": led,
        "A.Q1.2": insert * 0.1 / 0.3 if coils else 0,
        "A.Q2.2": insert * 0.042 / 0.3 if coils else 0,
        "A.U28.4": insert * 0.158 / 0.3 if coils else insert,
        "A.U29.4": analog,
        "W.A1.2": boost - analog,
    }
    insert_returns = data["A"].get("insert_returns_A")
    if insert_returns is not None:
        # Optional multi-load insert. Keep the independent 24 V return on U29.
        assert abs(sum(insert_returns.values()) - insert) < 1e-10
        assert {"Q1.2", "Q2.2"} <= insert_returns.keys()
        if "A.U28.4" in names:
            assert "U28.4" in insert_returns
        else:
            del inj["A.U28.4"]
        assert "U29.4" not in insert_returns
        for pin, current in insert_returns.items():
            assert current >= 0 and "A." + pin in names
            inj["A." + pin] = current
    elif coils and "coil_A" in data["W"]:
        k1, gain = data["W"]["coil_A"]
        assert insert >= k1 + gain
        inj.update({"A.Q1.2": k1, "A.Q2.2": gain, "A.U28.4": insert - k1 - gain})
    if regulated is not None:
        inj["W.U4.3"] = branch_input - insert - sum(sense.values())
        if retained:
            inj["W.R23.2"] = sense["R22.1"]
            inj["W.R25.2"] = sense["R24.1"]
            if switched:
                inj["W.U15.2"] = sense["U15.2"]
        inj["W.U3.7"] = logic
    if comparator:
        inj["W.U5.2"] = inj["W.R20.2"] = 0.00005
    for _, ret, current in (*monitor.values(), *retained.values()):
        inj["W." + ret] = inj.get("W." + ret, 0) + current
    if "divider_A" in data["W"]:
        inj["W.R42.2"] = data["W"]["divider_A"]
        inj["W.U10.1"] -= inj["W.R42.2"]
        assert inj["W.U10.1"] > 0
    rhs = np.array([inj.get(n, 0) for n in names])
    v = np.r_[0.0, np.linalg.solve(g[1:, 1:], rhs[1:])]
    assert np.max(abs(g @ v - rhs)) < 1e-8
    ground = dict(zip(names, v - v[1] / 2))
    returns = {p: (ground[p] - ground[q]) / link[line] for p, q, line in edges}
    assert (
        abs(returns["P.J4.2"] + returns["P.J4.4"] + returns["P.J5.5"] + returns["P.J6.6"] - seed - led) < 1e-8
    )

    # 23 mOhm cold nominal W.F1, 12 mOhm W.Q1, 45 mOhm W.U1. Source loss
    # applies up to J1 including adapter, captive lead and mating connection.
    if retained:
        # Matrix referenced to U1.5. Inject thirds of total at Q1, withdraw
        # the protection load locally, and let the rest flow out through U1.
        currents = {f"Q1.{i}": total / 3 for i in (1, 2, 3)}
        currents.update({pin: -load for pin, _, load in retained.values()})
        upstream = feed("W", "PROTECTED", currents)
        feed_loss = sum(upstream[f"Q1.{i}"] for i in (1, 2, 3)) / 3
    else:
        feed_loss = total * shared("W", "PROTECTED", 3)
    common = total * (
        23
        + 12
        + 45
        + extra_path
        + shared("W", "USB5", 2)
        + shared("W", "FUSED", 4)
    ) + feed_loss - before_switch * 45
    loads = {"J4.1": seed, "J4.3": led, "U2.1": boost}
    if regulated is None:
        loads["J3.1"] = insert
    else:
        loads.update({"U4.5": branch_input, "U3.14": logic})
    if comparator:
        loads.update({"U5.5": 0.00005, "R19.1": 0.00005, "C11.1": 0.0})
    loads.update({pin: current for pin, _, current in monitor.values()})
    star = feed("W", "STAR5", loads)
    seed_pad = feed("P", "VIN5", {"A1.39": seed})["A1.39"]
    lamp = feed("P", "+5V", {"U1.16": led, "U1.40": 0})
    branch = feed("A", "VIN5", {"F1.1": insert})["F1.1"]
    converter = feed("W", "BOOST5", {"A1.1": boost})["A1.1"]
    bus = 5100 - loss - common
    lamp_bus = bus - star["J4.3"] - led * link["J4.3"]
    if regulated is None:
        wire_source = bus - star["J3.1"]
    elif switched:
        after = insert + sense["R24.1"]
        out = feed("W", "REG5", {
            "U15.1": after + sense["U15.2"], "R17.1": 0.00021, "R22.1": sense["R22.1"]
        })
        loads = {"J3.1": insert, "R24.1": sense["R24.1"]}
        shunt_drop = 0
        if averaged:
            pre = feed("W", "LIMITED5", {"R39.1": after, "U16.4": 0})
            loads["U16.5"] = 0
            shunt_drop = pre["R39.1"] + data["W"].get("shunt_mOhm", 40.2) * after
        post = feed("W", "INSERT5", loads)
        before = regulated_mV + ground["W.R18.2"] + out["R17.1"] - out["U15.1"]
        # DBV worst hot resistance. R24 senses the connector side of U15.
        wire_source = before - 135 * after - shunt_drop - post["J3.1"]
    else:
        # Divider senses REG5 at R17.1, referred to its own return at R18.2.
        out = feed("W", "REG5", {"J3.1": insert, "R17.1": 0.00021, **sense})
        wire_source = regulated_mV + ground["W.R18.2"] + out["R17.1"] - out["J3.1"]
    local = {
        "Seed": bus - star["J4.1"] - seed * link["J4.1"] - seed_pad - ground["P.A1.40"],
        "VLED": lamp_bus - lamp["U1.16"] - ground["P.U1.41"],
        "VCC": lamp_bus - lamp["U1.40"] - ground["P.U1.31"],
        "F1_out": wire_source - insert * (link["J3"] + fuse) - branch - ground["A.J_PWR1.2"],
        "boost": bus - star["U2.1"] - boost * 135 - converter - ground["W.A1.2"],
    }
    if regulated is not None:
        local.update(
            latch=bus - star["U3.14"] - ground["W.U3.7"],
            regulator=bus - star["U4.5"] - ground["W.U4.3"],
            jack=wire_source - ground["W.J3.2"],
        )
        if switched:
            local.update(
                limiter=before - ground["W.U15.2"],
                uv_source=before - 135 * after - shunt_drop - post["R24.1"] - ground["W.R25.2"],
            )
        if comparator:
            local.update(
                comparator=bus - star["U5.5"] - ground["W.U5.2"],
                divider=bus - star["R19.1"] - ground["W.R20.2"],
                timer=bus - star["C11.1"] - ground["W.U2.2"],
            )
        for name, (pin, ret, _) in monitor.items():
            local[name] = bus - star[pin] - ground["W." + ret]
        if retained:
            for name, (pin, ret, _) in retained.items():
                local[name] = bus + (total - before_switch) * 45 + upstream[pin] - ground["W." + ret]
            # Local mismatch projected to the comparator input. Measure
            # dynamic error independently during shutdown.
            upper, lower = data["W"].get("ov_pair_ohm", (10000, 8960))
            beta = lower / (upper + lower)
            error = (
                beta * (out["R17.1"] - out["R22.1"] + ground["W.R18.2"])
                + (1-beta) * ground["W.R23.2"] - ground["W.U10.1"]
            )
            assert abs(error) < 2.5, error
        # C22 evaluates separate thresholds for each branch.
        spare = None
    else:
        spare = min(value - (4770 if ref == "F1_out" else 4750) for ref, value in local.items())
    return dict(
        input_A=total,
        local_mV=local,
        margin_mV=spare,
        audio_ground_mV=ground["P.A1.20"] - ground["A.J_AUD1.5"],
        audio_return_mA=returns["P.J5.5"] * 1000,
        logic_return_mA=returns["P.J6.6"] * 1000,
        control_ground_mV=ground["P.A1.40"] - ground["A.J_BP2.6"],
        dc_lead_mOhm=link["J4.1"],
        common_drop_mV=common,
        **({"insert_ground_mV": {
            n[2:]: value - ground["A.J_PWR1.2"] for n, value in ground.items() if n.startswith("A.")
        }} if insert_returns is not None else {}),
        **({
            "amplifier_reference_ground_mV": ground["W.U16.2"] - ground["W.U10.1"],
            "pickup_mOhm": (pre["R39.1"] - pre["U16.4"] + post["U16.5"]) / after,
            "U15_to_J3_mV": shunt_drop + post["J3.1"],
        } if averaged else {}),
        **({"divider_ground_shift_mV": (
            ground["W.U10.1"] + data["W"].get("divider_fraction", 0.301 / 1.301) * (ground["W.R42.2"] - ground["W.U10.1"])
            - ground["W.U16.2"]
        )} if "divider_A" in data["W"] else {}),
        **({"enable_offsets_mV": {
            "ref": ground["W.U10.1"] - ground["W.U4.9"],
            "low": ground["W.U18.2"] - ground["W.U4.9"],
            "bottom": ground["W.R44.2"] - ground["W.U4.9"],
            "load": ground["W.R46.2"] - ground["W.U4.9"],
            "bypass": ground["W.C17.2"] - ground["W.U4.9"],
            "local_bypass": ground["W.C39.2"] - ground["W.U18.2"],
            "feed": star["U4.5"] - star["R16.1"],
            "protected": upstream["U18.5"] - upstream["U10.4"],
        }} if "start" in retained else {}),
        **({"ov_sense_error_mV": error} if retained else {}),
    )


BOARDS = {
    "N": "c21/controller/panel",
    "P": "c12/controller/panel",
    "W": "c14/power/power",
    "A": "c19/audio/insert",
}
# First terminal is the local datum. Other columns give response to 1 A injection.
NETS = {
    "P.GND": "J4.2 J4.4 J5.5 J6.6 A1.20 A1.40 U1.31 U1.41",
    "W.GND": "J1.A12 J1.B12 J3.2 J4.2 J4.4 J24.3 A1.2",
    "A.GND": "J_PWR1.2 J_AUD1.5 J_BP2.6 J24.2 Q1.2 Q2.2 U28.4 U29.4 J_IN1.2 J_IN2.2 J_OUT1.2 J_OUT2.2",
    "P.VIN5": "J4.1 A1.39",
    "P.+5V": "J4.3 U1.16 U1.40",
    "W.USB5": "F1.1 J1.A9 J1.B9",
    "W.FUSED": "F1.2 Q1.5 Q1.6 Q1.7 Q1.8",
    "W.PROTECTED": "U1.5 Q1.1 Q1.2 Q1.3",
    "W.STAR5": "U1.6 J3.1 J4.1 J4.3 U2.1",
    "W.BOOST5": "U2.6 A1.1",
    "A.VIN5": "J_PWR1.1 F1.1",
}
NETS.update({"N." + key[2:]: v for key, v in NETS.items() if key.startswith("P.")})


def check(mesh=False):
    import hashlib
    import subprocess

    data = json.loads((ROOT / "copper.json").read_text())
    assert data.keys() == BOARDS.keys()
    for board, path in BOARDS.items():
        assert (
            data[board]["sha256"]
            == hashlib.sha256((ROOT.parent / (path + ".kicad_pcb")).read_bytes()).hexdigest()
        )
    assert {key + "." + net for key, obj in data.items() for net in obj["nets"]} == NETS.keys()
    for key, ports in NETS.items():
        b, net = key.split(".")
        runs = data[b]["nets"][net]
        assert [r["pitch"] for r in runs] == ([8, 10] if net == "GND" else [20, 22])
        for r in runs:
            z = np.array(r["mOhm"])
            assert r["ports"] == ports.split() and z.shape == (len(r["ports"]) - 1,) * 2
            assert np.allclose(z, z.T) and min(np.linalg.eigvalsh(z)) > 0
            if mesh:
                actual = json.loads(
                    subprocess.check_output(
                        ["/usr/bin/python3", ROOT.parent / "c21_mesh.py", key, str(r["pitch"])]
                    )
                )
                assert actual == r, key
    boost = 24.96 * (0.026 + 24.96 / 9900) / (0.7 * 4.75)
    design = json.loads((ROOT.parent / "c17/checks.json").read_text())["power_screen"]["assumed_input_A"]
    stress = (design - boost - 0.65, 0.35, 0.30, boost, 0.026)
    new = {**data, "P": data["N"]}

    def run(loads, **params):
        return solve(new, "direct", 20, *loads, **params)

    comparisons = {}
    for key, boards, harness in [
        ("reference", data, "reference"),
        ("panel_only", new, "reference"),
        ("both_headers", new, "heavy"),
        ("direct", new, "direct"),
    ]:
        comparisons[key] = {str(contact): solve(boards, harness, contact, *stress) for contact in [10, 20]}
    worst = run(stress)
    sensitivity = dict(
        coarse=run(stress, grid=0),
        source_5V=run(stress, loss=100),
        source_minus_5pct=run(stress, loss=5100 * 0.05),
        high_F1=run(stress, fuse=290),
        low_link=run(stress, seed_ground=1),
        high_link=run(stress, seed_ground=100),
        partial=run((0.50, 0.24, 0.16, 0.18, 0.02), loss=100),
        led_step=run((0, 0.24, 0, 0, 0)),
    )
    assert sensitivity["source_minus_5pct"]["local_mV"]["F1_out"] < 4770
    assert sensitivity["source_5V"]["margin_mV"] < 0 < worst["margin_mV"]
    assert abs(sensitivity["coarse"]["margin_mV"] - worst["margin_mV"]) < 5
    for c in ["10", "20"]:
        assert (
            0
            < comparisons["direct"][c]["audio_ground_mV"]
            < comparisons["both_headers"][c]["audio_ground_mV"]
            < comparisons["reference"][c]["audio_ground_mV"]
        )

    def rounded(v):
        if isinstance(v, list):
            return [rounded(t) for t in v]
        return {k: rounded(t) for k, t in v.items()} if isinstance(v, dict) else round(float(v), 6)

    return rounded(
        dict(
            stress_A=dict(zip(["seed", "led", "insert", "boost", "analog"], stress)),
            trace_mOhm={
                k: {net: [r["mOhm"][0][0] for r in data[k]["nets"][net]] for net in ["+5V", "VIN5"]}
                for k in ["P", "N"]
            },
            minimum_J1_mV=5100 - worst["margin_mV"],
            contact_mOhm=comparisons,
            sensitivity=sensitivity,
        )
    )
