"""C24 DC screens and ratiometric delayed fault latch."""

import math

import c22_dc
import c23_power
from c23_startup import WATTS
from c24_design import POWER, ROOT, contract
from c24_ports import NETS

# Includes offsets, hysteresis, input bias on the divider and ground offsets.
ERROR = 0.040
TOP, BOTTOM = 100000, 36500
FRACTION_MIN = BOTTOM * 0.998 / (BOTTOM * 0.998 + TOP * 1.015)
FRACTION_MAX = BOTTOM * 1.002 / (BOTTOM * 1.002 + TOP * 0.985)


def window(excursion):
    # Bound the voltage on C11, including adverse steps in the local supply.
    low, high = 4.50, 4.50 + excursion
    assert 0 <= excursion <= 1
    r_min, r_max = 98500, 101500
    r14 = 2200 * 1.015
    initial = (2 * 10150 + r_max) * 1e-6
    charge_fast, charge_slow = high + r_min * 1e-6, low - 0.18 - r_max * 1e-6
    earliest = (1 - FRACTION_MAX) * low - ERROR - r14 * 1e-6
    latest = (1 - FRACTION_MIN) * high + ERROR + r14 * 1e-6
    early = r_min * 4.15e-6 * math.log((charge_fast - initial) / (charge_fast - earliest))
    # Add 11 ms FAULT deglitch and 1 ms for comparator/latch switching.
    late = (
        r_max * 5.17e-6 * math.log((charge_slow + initial) / (charge_slow - latest)) + 0.012
        if charge_slow > latest
        else None
    )
    return early, late


def timing():
    t = c23_power.timing()
    early, late = window(0.10)
    load = 24.96 * (0.026 + 24.96 / 9850.5)

    def charge(power):
        return t["C7_ms"] + 1000 * 0.5 * 320e-6 * 1.20 * 24.96**2 / (power - load)

    assert abs(charge(WATTS) - t["energy_charge_ms"]) < 1e-6
    assert charge(0.999) + 17.9 < 1000 * early < 1000 * late < t["late_ms"]
    assert window(1)[0] * 1000 < charge(0.999)
    clamp = 5.5 / (2200 * 0.985)
    assert clamp < 0.010
    t.update(
        ratio_min=FRACTION_MIN,
        ratio_max=FRACTION_MAX,
        threshold_budget_mV=ERROR * 1000,
        steady_early_ms=window(0)[0] * 1000,
        steady_late_ms=window(0)[1] * 1000,
        early_ms=early * 1000,
        late_ms=late * 1000,
        early_margin_ms=early * 1000 - charge(WATTS),
        reduced_charge_ms=charge(0.999),
        reduced_margin_ms=early * 1000 - charge(0.999),
        branch_energy_J=5.5 * c23_power.LIMIT_HIGH * late,
        adverse_early_ms=window(1)[0] * 1000,
        adverse_late_ms=None if window(1)[1] is None else window(1)[1] * 1000,
        clamp_current_mA=clamp * 1000,
    )
    return t


def check(mesh=False):
    parts = {p["ref"]: p["part"] for p in contract()}
    for ref, ohms in {
        "R5": 54900,
        "R9": 10000,
        "R10": 100000,
        "R14": 2200,
        "R15": 1300,
        "R19": TOP,
        "R20": BOTTOM,
    }.items():
        assert float(parts[ref].split("k")[0]) * 1000 == ohms
    assert parts["C8"] == "220u 50V" and parts["C11"] == "4.7u 16V X7R"
    data = c22_dc.copper(mesh, root=ROOT, nets=NETS, flag="--c24")
    result = c23_power.evaluate(data, POWER / "power.kicad_pcb", "C24", timing())
    result["copper_revision"] = result.pop("copper_inherited_from")
    return result


if __name__ == "__main__":
    result = check()
    for name, row in result.pop("cases").items():
        print(name, row["input_A"], row["margin_mV"], row["local_mV"]["timer"])
    print(result)
