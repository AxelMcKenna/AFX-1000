"""Validate a copy of quote.csv against the entire DIY order. Use GST-inclusive NZD."""

import argparse
import csv
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(source):
    groups = json.loads((ROOT / "cost-check.json").read_text(), parse_float=Decimal)["by_group"]
    with (ROOT / "orders.csv").open() as stream:
        orders = list(csv.DictReader(stream))
    if set(groups) != {r["group"] for r in orders}:
        raise ValueError("Refresh the quote template for the current order groups")
    with source.open() as stream:
        rows = list(csv.DictReader(stream))
    if sorted(r["group"] for r in rows) != sorted(groups):
        raise ValueError("Include each order group exactly once")
    missing = []
    total = Decimal(0)
    for row in rows:
        if None in row or None in row.values():
            raise ValueError("Check the number of columns in the quote")
        group = row["group"]
        amount = row["actual_nzd_incl_gst"].strip()
        if Decimal(row["estimated_nzd"]) != groups[group]:
            raise ValueError("Stale estimate for " + group)
        if (
            not amount
            or not row["supplier_and_evidence"].strip()
            or row["all_lots_verified"].strip().lower() != "yes"
        ):
            missing.append(group)
            continue
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", amount):
            raise ValueError("Require non-negative NZD to cents for " + group)
        total += Decimal(amount)
    if missing:
        raise ValueError("Missing price, evidence or lot confirmation for " + ", ".join(missing))
    if total <= 0:
        raise ValueError("Require a positive delivered total")
    return total


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    try:
        total = check(p.parse_args().source)
    except (ValueError, KeyError, ArithmeticError, OSError, csv.Error) as error:
        p.error(str(error))
    target = Decimal(json.loads((ROOT / "cost-check.json").read_text())["target_nzd"])
    delta = total - target
    comparison = "at" if not delta else f"NZ${abs(delta):.2f} " + ("above" if delta > 0 else "below")
    print(
        f"Reported delivered NZ${total:.2f} including GST, {comparison} the NZ${target} target. "
        "Verify records separately. No order authorised."
    )
