"""C36. Bound actual 5 V loads, then solve the existing harness at those currents."""

import itertools
import json

import c22_dc
import c35_ports
from c23_power import LIMIT_HIGH, LIMIT_LOW, R15
from c36_design import BASE, OLD, POWER, pcb


def allocation(h1=False):
    # Check every 5 V consumer, including clamps which may inject current.
    parts = json.loads(
        (BASE / ("c37/audio/components.json" if h1 else "c34/audio/components.json")).read_text()
    )
    names = {p["ref"]: p["part"] for p in parts if any(pin["net"] == "+5V" for pin in p["pins"])}
    assert set(names) == set("F1 C500 C501 R500 U28 C400 D410 D412 K1 U27 C30 K2 K3 D2 R57".split())
    assert (
        names["K1"] == ("G5V-2-H1 DC5" if h1 else "G5V-2 DC5")
        and names["K2"] == names["K3"] == "G6K-2F-Y DC5"
    )
    factor = 0.9 * (1 - 0.00393 * 23)
    relays = [5.25 / (r * factor) for r in (166.7 if h1 else 50, 237 / 2)]
    assert relays[0] < (0.039 if h1 else 0.129) and relays[1] < 0.055
    # Qualification allocations for the steady state only, not IC guarantees.
    # Allow a full rail across each feedback branch. Bound both Seed inputs
    # separately incl AC coupling, R413/R433 and capacitive currents.
    loads = dict(
        bias=5.25 / (9.1 * 0.998),
        sense=5.25 / (4.99 * 0.998),
        feedback=4 * 5.25 / (6.19 * 0.998),
        dual_iq=3,
        feedback_caps=2 * 2 * 3.141593 * 20000 * 120e-12 * 5.25 * 1e3,
        to_seed=2 * 5.5,
        supervisor_and_clamp=1.5,
        leakage=2,
    )
    assert sum(loads.values()) < 25
    return dict(
        cold_mA=[round(i * 1000, 4) for i in relays],
        electronics_mA={k: round(v, 4) for k, v in loads.items()},
        allocated_mA=round(sum(loads.values()), 4),
        total_with_25mA=round(sum(relays) * 1000 + 25, 4),
    )


def check(h1=False, mesh=False):
    # The plot audit independently compares C35 and C36 Gerber / drill features.
    assert pcb() == (POWER / "power.kicad_pcb").read_text()
    data = (
        c22_dc.copper(mesh, root=BASE / "c37", nets=c35_ports.NETS, flag="--c37")
        if h1
        else c22_dc.copper(False, root=OLD.parent, nets=c35_ports.NETS)
    )
    data["A"] = json.loads((BASE / "c34/copper.json").read_text())["A"]
    from c33_fault import DIVIDER

    data["W"].update(ov_pair_ohm=DIVIDER, reference_A=0.00036, divider_A=0.000195, shunt_mOhm=41.5)
    currents = (0.039, 0.055) if h1 else (0.129, 0.055)
    running = 0.125 if h1 else 0.210
    if h1:
        # U10 sources both its own quiescent current and the trip divider.
        assert 2.5 * 1.0025 / (14640 * 0.998) < 0.000172
        data["W"].update(reference_A=0.000366, divider_A=0.000172, divider_fraction=6190 / 14640)
        assert allocation(True)["total_with_25mA"] < 125
    low, high = c22_dc.feedback()
    floor = 3334 / (R15 * 1.002) * 0.88
    grid = itertools.product(
        (4845, 5100, 5355),
        (low, high),
        (100, 200, 290),
        (0, 1),
        (10, 20),
        (0, 20),
        (None, LIMIT_LOW, LIMIT_HIGH),
    )
    runs = []
    for source, target, fuse, g, contact, extra, limit in grid:
        for load, split in ((running, currents), (0.125, None), (0.010, None)):
            data["W"]["coil_A"] = split
            row = c22_dc.scenario(
                data,
                source,
                target,
                fuse=fuse,
                grid=g,
                contact=contact,
                extra=extra,
                limit=limit,
                insert=load,
                coils=bool(split),
            )
            assert row["local_mV"]["F1_out"] < 5250 and max(row["local_mV"].values()) < 5500
            assert row["input_A"] < floor and row["margin_mV"] > 0, (fuse, row["margin_mV"])
            assert min(row["local_mV"][k] for k in ("amplifier", "overload")) > 4500
            runs.append(dict(row, fuse=fuse))
    margins = {
        str(f): round(min(r["insert_margin_mV"] for r in runs if r["fuse"] == f), 4)
        for f in (100, 200, 290)
    }
    assert max(abs(r["divider_ground_shift_mV"]) for r in runs) < 2
    worst = max(r["input_A"] for r in runs)
    assert 0 < min(r["pickup_mOhm"] for r in runs) < max(r["pickup_mOhm"] for r in runs) < 1
    assert max(abs(r["amplifier_reference_ground_mV"]) for r in runs) < 2
    data["W"]["coil_A"] = currents
    assert c22_dc.scenario(data, 4700, low, insert=running)["margin_mV"] < 0
    assert (
        c22_dc.scenario(data, 4845, low, fuse=1200 if h1 else 600, insert=running)["insert_margin_mV"] < 0
    )
    assert (
        c22_dc.scenario(data, 4845, high, limit=LIMIT_HIGH, insert=running, seed=1.25 if h1 else 1.10)[
            "input_A"
        ]
        > floor
    )
    return dict(
        allocation=allocation(h1),
        cases=len(runs),
        insert_margin_mV=margins,
        max_steady_A=round(max(r["input_A"] for r in runs if r["boost_A"] < LIMIT_LOW), 6),
        max_divider_ground_shift_mV=round(max(abs(r["divider_ground_shift_mV"]) for r in runs), 6),
        max_current_A=round(worst, 6),
        breaker_margin_mA=round((floor - worst) * 1000, 4),
        minimum_margin_mV=round(min(r["margin_mV"] for r in runs), 4),
        max_switched_path_mV=round(max(r["U15_to_J3_mV"] for r in runs), 5),
        max_ground_difference_mV=round(max(abs(r["amplifier_reference_ground_mV"]) for r in runs), 6),
        pickup_mOhm=[round(fun(r["pickup_mOhm"] for r in runs), 6) for fun in (min, max)],
    )


if __name__ == "__main__":
    print(check())
