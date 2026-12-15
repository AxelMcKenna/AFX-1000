"""Pay for one complete build. Compare the same lots and exchange rate as C05."""

import json
from decimal import Decimal as D

from c05_costs import money
from c05_signal import NEW, PCB, PROBES, RATIOS
from c06_power import ROOT
from costs import RATE, caps, estimate
from procurement import groups_for_quote, pricing, read, signal_parts, write


def scenario(bom, signal, quotes=None):
    quotes = quotes or {}
    prices = {r["device"]: D(r["usd_before_gst"]) for r in read("ic-prices.csv")}
    fitted = sum(prices[r["Part_or_value"]] for r in bom if r["Reference"].startswith("U")) * RATE
    base = estimate(bom, fitted, signal=signal)
    adj, lines = pricing(bom, quotes)
    return {k: quotes.get(k, v + adj[k] * RATE) for k, v in base.items()}, lines


def report():
    signal = signal_parts()
    for ref, val in RATIOS.items():
        signal[ref]["value"] = val
    old, _ = scenario(read("c04/bom.csv"), signal)
    bom = read("c06/bom.csv")
    new, lines = scenario(bom, signal)
    assert money(sum(old.values())) == 1603.77
    assert {k for k in old if new[k] != old[k]} == {"supply"}
    assert len(bom) == 402
    for line in lines:
        if line["mpn"] == "ADP5071AREZ":
            line["basis"] = "ADI list x1.7 allowance, one-off price unknown"
    write("c06/purchase.csv", lines)
    write("c06/kitting.csv", groups_for_quote(bom, signal=signal, board_path=NEW / PCB, omit=PROBES))
    inputs = read("c06/quotes.csv")
    assert len(inputs) == len(caps) and {r["category"] for r in inputs} == caps.keys()
    paid = {r["category"]: D(r["landed_nzd"]) for r in inputs if r["landed_nzd"].strip()}
    if not all(v.is_finite() and v >= 0 and v == v.quantize(D(".01")) for v in paid.values()):
        raise ValueError("Expected NZD costs in cents")
    actual, _ = scenario(bom, signal, paid)
    cost = sum(new.values())
    inherited = json.loads((ROOT.parent / "c05/cost-check.json").read_text())
    results = dict(
        one_unit=True,
        currency="NZD",
        gst_percent=15,
        nzd_per_usd=1.856944,
        delivery_usd_allowance=55,
        order_minimum_and_spares_usd_allowance=40,
        estimated_lots={k: money(v) for k, v in new.items()},
        earlier_total=money(sum(old.values())),
        estimated_total=money(cost),
        saving=money(sum(old.values()) - cost),
        gap_to_900=money(cost - 900),
        excluding_supply=money(cost - new["supply"]),
        excluding_pcbs_hardware_and_freight=money(sum(new[k] for k in ("signal", "seed", "supply", "panel"))),
        remaining_for_everything_except_seed_signal_supply=money(
            900 - new["seed"] - new["signal"] - new["supply"]
        ),
        unquoted=sorted(caps.keys() - paid.keys()),
        scenario_total=money(sum(actual.values())),
        fully_quoted_below_900=len(paid) == len(caps) and sum(actual.values()) < 900,
        missing_costs_if_unquoted=inherited["missing_costs_if_unquoted"],
    )
    (ROOT / "cost-check.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


if __name__ == "__main__":
    print(report())
