"""Reconcile purchase limits with the C01 IC schedule. Unpriced lots stay open."""

import csv
import json
from collections import Counter
from decimal import Decimal as D

from design import HERE, OUT

RATE = D("1.856944") * D("1.15")
caps = {"seed": 75, "signal": 320, "supply": 170, "pcbs": 100, "panel": 100, "hardware": 55, "freight": 60}


def model(quotes):
    bom = list(csv.DictReader((OUT / "bom.csv").read_text().splitlines()))
    chips = Counter(c["Part_or_value"] for c in bom if c["Reference"].startswith("U"))
    prices = {r["device"]: r for r in csv.DictReader((HERE / "ic-prices.csv").read_text().splitlines())}
    assert set(chips) == set(prices)
    fitted = sum(n * D(prices[v]["usd_before_gst"]) for v, n in chips.items()) * RATE
    assert set(quotes) == set(caps)
    values = {k: D(v) for k, v in quotes.items() if v.strip()}
    if any(not x.is_finite() or x < 0 for x in values.values()):
        raise ValueError("Use non-negative landed NZD amounts")
    # A complete replacement quote for the power lot supersedes the IC screen.
    used = {k: values.get(k, D(v)) for k, v in caps.items()}
    if "supply" not in values:
        used["supply"] = max(used["supply"], fitted)
    total = sum(used.values())
    return dict(
        currency="NZD",
        gst_included=True,
        cap_sum=sum(caps.values()),
        power_ic_count=sum(chips.values()),
        power_ic_screen=round(float(fitted), 2),
        partial_screen_plus_other_caps=round(float(total), 2),
        unquoted=sorted(set(caps) - set(values)),
        fully_quoted_below_900=len(values) == len(caps) and total < D(900),
    )


if __name__ == "__main__":
    with (HERE / "quotes.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(caps)
    result = model({r["category"]: r["landed_nzd"] for r in rows})
    (HERE / "cost-check.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)
