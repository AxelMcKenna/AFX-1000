"""Single-fault and independent resistor tolerance checks. Voltages in mV, resistances in ohms."""

import itertools
import json
import math

from c37_shop import table
from c46_dc import BALLAST, K1_MAX, OTHER, factor
from c47_design import REFS, ROOT, STRINGS


def sweep():
    # One open or short, including a bridge across both strings as a separate
    # assembly fault. Never assume a supply trip or multiple simultaneous faults.
    for fault, index in [
        ("intact", None),
        ("short_K3", None),
        ("bridge_bank", None),
        *itertools.product(("open", "short"), range(4)),
    ]:
        for values in itertools.product((BALLAST * 0.98, BALLAST * 1.02), repeat=4):
            r = list(values)
            if index is not None:
                r[index] = math.inf if fault == "open" else 0.0
            a, b = sum(r[:2]), sum(r[2:])
            req = 0 if fault == "bridge_bank" else 1 / (1 / a + 1 / b)
            for supply, room, temp in itertools.product((4750, 5250), (162, 198), (0, 23, 50, 70, 85)):
                coil = 0 if fault == "short_K3" else room * factor(temp)
                current = supply / (coil + req)
                pair = current * req
                branch = (pair / a, pair / b)
                power = [0 if math.isinf(v) else v * branch[i // 2] ** 2 / 1000 for i, v in enumerate(r)]
                assert math.isclose(sum(power), pair * current / 1000, abs_tol=1e-10)
                assert req == 0 or math.isclose(sum(branch), current)
                yield dict(
                    fault=fault if index is None else fault + "_" + REFS[index],
                    effective_ohm=req,
                    coil_mV=coil * current,
                    coil_mW=coil * current**2 / 1000,
                    max_part_mW=max(power),
                    sum_mW=sum(power),
                    total_mA=K1_MAX + OTHER + current,
                    pickup_mV=coil * current - 2550 * factor(temp) if coil else None,
                )


def check(save=False):
    spec = json.loads((ROOT / "audio/components.json").read_text())
    pins = {p["ref"]: [pin["net"] for pin in p["pins"]] for p in spec}
    for a, b, net in STRINGS:
        assert pins[a] == ["K3_RETURN", net] and pins[b] == [net, "GAIN_LOW"]
        assert {r for r, ns in pins.items() if net in ns} == {a, b}
    assert {r for r, ns in pins.items() if "K3_RETURN" in ns} == {"K3", "R541", "R544"}
    assert {r for r, ns in pins.items() if "GAIN_LOW" in ns} == {"Q2", "D2", "R543", "R545"}
    rows = []
    for key, group in itertools.groupby(sweep(), key=lambda r: r["fault"]):
        cases = list(group)

        def high(k):
            return round(max(v[k] for v in cases), 4)

        def low(k):
            return round(min(v[k] for v in cases), 4)

        rows.append(
            dict(
                fault=key,
                cases=len(cases),
                min_ohm=low("effective_ohm"),
                max_ohm=high("effective_ohm"),
                coil_max_mV=high("coil_mV"),
                coil_max_mW=high("coil_mW"),
                part_max_mW=high("max_part_mW"),
                bank_max_mW=high("sum_mW"),
                insert_max_mA=high("total_mA"),
                min_pickup_margin_mV=low("pickup_mV") if key != "short_K3" else "",
            )
        )
    n = sum(r["cases"] for r in rows)
    assert n == 3520 and len(rows) == 11
    assert rows[0]["min_ohm"] == 80.36 and rows[0]["max_ohm"] == 83.64
    assert rows[0]["min_pickup_margin_mV"] > 170
    assert all(r["min_pickup_margin_mV"] < 0 for r in rows if r["fault"].startswith("open"))
    # For a shorted winding each string is across the supply. An individual
    # part's maximum follows from (r+s)^2 >= 4*r*s, including interior values.
    bound = 5250**2 / (4 * BALLAST * 0.98) / 1000
    assert rows[1]["part_max_mW"] == round(bound, 4)
    table(ROOT / "faults.csv", rows, save)
    return dict(
        cases=n, shorted_winding_per_part_mW=round(bound, 4), shorted_winding_total_mW=rows[1]["bank_max_mW"]
    )
