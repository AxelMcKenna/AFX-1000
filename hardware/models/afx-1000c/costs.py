"""Reconcile purchase limits with the C02 IC schedule. Unpriced lots stay open."""

import csv
import json
import re
from collections import Counter
from decimal import Decimal as D

from design import HERE, OUT
from procurement import groups_for_quote, pricing, signal_parts, write

RATE = D("1.856944") * D("1.15")
caps = {"seed": 75, "signal": 320, "supply": 170, "pcbs": 100, "panel": 100, "hardware": 55, "freight": 60}


def estimate(bom, fitted, *, signal=None):
    # One DIY build, optimistic single-unit prices. USD before GST.
    if signal is None:
        signal = signal_parts()
    devices = Counter(c["value"] for r, c in signal.items() if "_U" in r)
    assert devices.pop("DaisySeed3") == 1
    prices = {
        r["device"]: D(r["usd_before_gst"])
        for r in csv.DictReader((HERE / "signal-prices.csv").read_text().splitlines())
    }
    assert set(devices) == set(prices)
    result = {k: D(0) for k in caps}

    def add(key, usd):
        result[key] += D(str(usd)) * RATE

    add("signal", sum(devices[k] * price for k, price in prices.items()))
    add("seed", "34.99")  # https://daisy.audio/products/seed3
    add("signal", 20)  # ESS allowance, missing approved package
    add("signal", sum(3 for r in signal if "_K" in r))
    add("signal", 6)  # clock, small semiconductors
    result["supply"] += fitted
    add("supply", 18)  # external adapter
    add("supply", 6)  # small semiconductors
    add("supply", D("1.4") * sum(c["Reference"].startswith("L") for c in bom))

    def passive(key, ref, value):
        if ref.startswith("R"):
            if value == "33R 1% 2W":
                unit = "0.50"
            elif "0.01%" in value:
                unit = "0.65" if value.startswith("10k ") else "1.20"
            elif "0.05%" in value:
                unit = "0.35"
            elif re.search(r"0\.(1|02)%|TNPW|shunt|WSLT", value, re.I):
                unit = "0.12"
            else:
                unit = "0.02"
        elif ref.startswith("C"):
            if re.search(r"electrolytic|film|PET|WIMA|tantalum", value, re.I):
                unit = "0.50"
            elif re.search(r"([1-9][0-9]nF|100nF) ?[0-9]+V C0G|22uF|47uF|10uF 50V", value, re.I):
                unit = "0.27"
            else:
                unit = "0.03"
        else:
            return
        add(key, unit)

    for ref, c in signal.items():
        passive("signal", ref.split("_")[-1], c["value"])
    for c in bom:
        passive("supply", c["Reference"], c["Part_or_value"])
    # Prototype lots for S06, C02 and panel boards. Via treatment unquoted.
    add("pcbs", 55 + 22 + 40)
    # Switches, pots, panel electronics and printed housing with cooling.
    add("panel", D(".18") * 29 + D("1.50") * 10 + 35 + 25)
    add("hardware", 45 + 45)  # connectors and harnesses, assembly supplies
    add("freight", 55 + 40)  # shipping, spares and order minimums
    return result


def model(quotes):
    bom = list(csv.DictReader((OUT / "bom.csv").read_text().splitlines()))
    chips = Counter(c["Part_or_value"] for c in bom if c["Reference"].startswith("U"))
    prices = {r["device"]: r for r in csv.DictReader((HERE / "ic-prices.csv").read_text().splitlines())}
    assert set(chips) <= set(prices)
    fitted = sum(n * D(prices[v]["usd_before_gst"]) for v, n in chips.items()) * RATE
    assert set(quotes) == set(caps)
    values = {k: D(v) for k, v in quotes.items() if v.strip()}
    if any(not x.is_finite() or x < 0 for x in values.values()):
        raise ValueError("Use non-negative landed NZD amounts")
    # A complete replacement quote for the power lot supersedes the IC screen.
    baseline = estimate(bom, fitted)
    changes, _ = pricing(bom, values)
    used = {k: values.get(k, v + changes[k] * RATE) for k, v in baseline.items()}
    delta, rows = pricing(bom)
    scenario = {k: v + delta[k] * RATE for k, v in baseline.items()}
    total = sum(used.values())
    return dict(
        currency="NZD",
        gst_included=True,
        cap_sum=sum(caps.values()),
        power_ic_count=sum(chips.values()),
        c02_total=round(float(sum(baseline.values())), 2),
        c03_sourcing_savings=round(float(-sum(delta.values()) * RATE), 2),
        catalog_lines=sum(bool(row["sku"]) for row in rows),
        c03_without_pcbs_hardware_freight=round(
            float(sum(scenario[k] for k in ("signal", "supply", "seed", "panel"))), 2
        ),
        c02_power_ic_screen=round(float(fitted), 2),
        scenario_nzd={k: float(v.quantize(D(".01"))) for k, v in used.items()},
        scenario_total=round(float(total), 2),
        gap_to_900=round(float(total - 900), 2),
        missing_costs_if_unquoted=[
            "downstream protection and startup circuit",
            "extra cost of filled and capped vias, panel tooling and sensor board",
            "test equipment, labour and redesign",
        ],
        unquoted=sorted(set(caps) - set(values)),
        fully_quoted_below_900=len(values) == len(caps) and total < D(900),
    )


if __name__ == "__main__":
    with (HERE / "quotes.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(caps)
    from procurement import read

    bom = read("power/bom.csv")
    write("purchase.csv", pricing(bom)[1])
    write("kitting.csv", groups_for_quote(bom))
    result = model({r["category"]: r["landed_nzd"] for r in rows})
    (HERE / "cost-check.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)
