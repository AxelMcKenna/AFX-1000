"""Check the C48B USB supply using the matched DC network and a separate charge budget."""

import itertools
import json

import c22_dc
import c46_dc as dc
import c47_ports
from c23_power import LIMIT_HIGH, R15
from c37_shop import table
from c48_dc import panel_network
from c48_design import BASE, ROOT

# The 12% trip variation at 1.30k is an estimate, not an interpolated guarantee.
BREAKER = 3334 / (R15 * 1.002) * 0.88
# LED allowance in A, insert in mA, boost input in A (None for steady), coils
STATES = {
    "steady": (0.350, dc.RUN, None, True),
    "recovery": (0.350, dc.RUN, LIMIT_HIGH, True),
    "boost_start": (0.030, dc.OTHER, LIMIT_HIGH, False),
    "overlap_dark": (0.030, 456, LIMIT_HIGH, False),
    "overlap_lit": (0.350, 456, LIMIT_HIGH, False),
}
# 5% load allowance, plus example symmetric ripple, then additive line variation.
INPUTS = (4683, 4785, 4845, 5100, 5355, 5415, 5517)


def verify_power():
    parts = {p["ref"]: p for p in json.loads((BASE / "c46/power/components.json").read_text())}
    assert parts["U1"]["part"] == "TPS259474LRPWR" and parts["R15"]["part"] == "1.30k 0.1%"
    assert R15 == 1300 and dc.RUN == 95 and LIMIT_HIGH == 0.545
    assert parts["R38"]["part"] == "64.9k 0.1%" and parts["U15"]["part"] == "TPS2553DBVR-1"
    pins = {ref + "." + str(pin["number"]): pin["net"] for ref, p in parts.items() for pin in p["pins"]}
    for net, group in [
        ("STAR5", "U1.6 U2.1 U4.5 U7.6 R14.1"),
        ("READY", "U7.1 U3.1 U3.10"),
        ("BOOST_EN", "U3.11 U2.3 U5.1"),
        ("REG5", "U4.1 U15.1 U15.3"),
        ("GND", "R15.2 R38.2"),
        ("MAIN_ILM", "U1.9 R15.1"),
        ("INSERT_ILIM", "U15.5 R38.1"),
    ]:
        assert all(pins[p] == net for p in group.split()), net
    assert pins["U1.10"] is None
    bank = [
        p
        for p in parts.values()
        if p["ref"].startswith("C") and p["pins"][0]["net"] == "REG5" and p["pins"][1]["net"] == "GND"
    ]
    assert len(bank) == 9 and all(p["part"] == "10u 25V X5R" for p in bank)


def run_case(data, state, source, target, grid, contact, extra):
    led, insert, boost, coils = state
    k1, k3 = dc.PROFILES["send" if coils else "dry"]
    # Stress the full budget, allocating residual current to the remote reservoir.
    distribution = {"Q1.2": k1, "Q2.2": k3, "C500.2": insert - k1 - k3}
    assert min(distribution.values()) >= 0
    data["A"]["insert_returns_A"] = {k: v / 1000 for k, v in distribution.items()}
    row = c22_dc.scenario(
        data,
        source,
        target,
        insert=insert / 1000,
        led=led,
        grid=grid,
        limit=boost,
        contact=contact,
        extra=extra,
        fuse=290,
    )
    local = row["local_mV"]
    # During recharge the downstream reservoir has not yet reached regulation.
    logic = min(
        local[k]
        for k in (
            "latch",
            "clock",
            "supervisor",
            "logic",
            "amplifier",
            "overload",
            "memory",
            "window",
            "reference",
            "inhibit",
            "discharge",
            "invert",
            "run_feed",
            "code",
            "sense",
            "flag",
        )
    )
    floor = min(
        logic - 4500,
        local["boost"] - 4450,
        local["regulator"] - 4450,
        local["Seed"] - 4250,
        local["VLED"] - 4350,
        local["VCC"] - 4350,
    )
    return dict(
        input_mA=row["input_A"] * 1000,
        logic_mV=logic,
        boost_mV=local["boost"],
        regulator_mV=local["regulator"],
        operating_margin_mV=floor,
        highest_mV=max(local.values()),
    )


def overlap(data, limits):
    # Find how sensitive the simultaneous-limit case is to display load at J4.
    rows = []
    for led, insert in itertools.product((30, 120, 150, 180, 190, 200, 240, 350), limits):
        state = (led / 1000, insert, LIMIT_HIGH, False)
        trials = [
            run_case(data, state, 4845, *corner)
            for corner in itertools.product(c22_dc.feedback(), (0, 1), (10, 20), (0, 20))
        ]
        demand = max(t["input_mA"] for t in trials)
        boost = min(t["boost_mV"] for t in trials)
        if limits == (362, 456):
            assert (demand < BREAKER * 1000) == (led <= 190 if insert == 456 else led <= 240)
        else:
            assert demand < BREAKER * 1000 and boost > 4450
        rows.append(
            dict(
                display_mA=led,
                insert_mA=insert,
                peak_input_mA=round(demand, 3),
                headroom_mA=round(BREAKER * 1000 - demand, 3),
                minimum_boost_mV=round(boost, 3),
            )
        )
    return rows


def ramp(maximum=456):
    # Sensitivity at the high end of simultaneous linear ramps. The 20 mA
    # allowance includes supervision, converter bias and the feedback networks.
    cases = []
    for panel_ms, reg_ms, reg_uf in itertools.product((10, 21, 58.46), (1, 2, 5, 10), (50, 108)):
        charging = (564 + 1.2 * (24 + 26.1)) * 5.355 / panel_ms
        reg = reg_uf * 5.17 / reg_ms
        total = 851.36 + 30 + 20 + charging + (maximum + reg) * 5.17 / (4.45 * 0.8)
        cases.append(
            dict(
                star_ms=panel_ms,
                reg_ms=reg_ms,
                bank_uF=reg_uf,
                star_charge_mA=round(charging, 3),
                bank_charge_mA=round(reg, 3),
                input_mA=round(total, 3),
                headroom_mA=round(BREAKER * 1000 - total, 3),
            )
        )
    assert min(c["headroom_mA"] for c in cases) < 0
    return cases


def check(save=False, *, root=ROOT, limits=(362, 456)):
    states = STATES.copy()
    for name in ("overlap_dark", "overlap_lit"):
        led, _, boost, coil = states[name]
        states[name] = (led, limits[1], boost, coil)
    verify_power()
    data = dc.circuits(BASE / "c47", c47_ports)
    data["P"], _ = panel_network()
    table(root / "startup.csv", ramp(limits[1]), save)
    table(root / "overlap.csv", overlap(data, limits), save)
    results = []
    for harness, source, state in itertools.product(("equal", "trial"), INPUTS, states):
        data["P"]["J4_mm"] = [170] * 4 if harness == "equal" else [170, 161, 152, 143]
        trials = [
            run_case(data, states[state], source, *corner)
            for corner in itertools.product(c22_dc.feedback(), (0, 1), (10, 20), (0, 20))
        ]
        worst = {
            k: (max if k in ("input_mA", "highest_mV") else min)(t[k] for t in trials) for k in trials[0]
        }
        worst["breaker_headroom_mA"] = BREAKER * 1000 - worst["input_mA"]
        if 4845 <= source <= 5355:
            if state == "overlap_lit" and limits == (362, 456):
                assert worst["breaker_headroom_mA"] < 0
            else:
                assert min(worst["breaker_headroom_mA"], worst["operating_margin_mV"]) > 0
                assert worst["highest_mV"] < 5500
        if state == "recovery" and source == 4785:
            assert worst["boost_mV"] < 4450
        results.append(
            dict(
                harness=harness,
                source_mV=source,
                state=state,
                **{k: round(float(v), 3) for k, v in worst.items()},
            )
        )
    table(root / "source.csv", results, save)
    return dict(
        cases=len(results) * len(trials),
        breaker_estimate_mA=round(BREAKER * 1000, 3),
        allowed_input_mV=[4845, 5355],
        lit_overlap="outside breaker budget" if limits == (362, 456) else "inside estimated static budget",
        worst_at_floor=[r for r in results if r["source_mV"] == 4845 and r["harness"] == "equal"],
    )


if __name__ == "__main__":
    print(check())
