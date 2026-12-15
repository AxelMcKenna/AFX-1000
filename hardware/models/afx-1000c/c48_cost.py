"""Reconcile the one-unit C10 and C48B estimates including cash paid for minimum lots."""

from collections import Counter
from decimal import Decimal as D

from c37_shop import table
from c48_design import BASE, ROOT
from verify_c10 import rows


def breakdown(items):
    totals = Counter()
    references = set()
    for row in items:
        assert row["currency"] in ("USD", "NZD")
        # USD list prices exclude tax. Local inputs already include GST.
        rate = D("1.856944") * D("1.15") if row["currency"] == "USD" else D(1)
        paid = D(row["nzd_incl_gst"])
        gross = D(row["unit"]) * D(row["paid_qty"]) * rate
        assert abs(paid - gross) <= D("0.005"), row["order"]
        totals[row["group"]] += paid
        for ref in row["placements"].split():
            assert ref not in references, ref
            references.add(ref)
    return totals


def compare(save):
    original = breakdown(rows(BASE / "c10/orders.csv"))
    current = breakdown(rows(ROOT / "orders.csv"))
    assert original.total() == D("637.62") and current.total() == D("873.85")
    groups = sorted(original.keys() | current.keys(), key=lambda g: (original[g] - current[g], g))
    original["Total"] = original.total()
    current["Total"] = current.total()
    data = [
        dict(
            group=g,
            C10_NZD=f"{original[g]:.2f}",
            C48B_NZD=f"{current[g]:.2f}",
            change_NZD=f"{current[g] - original[g]:.2f}",
        )
        for g in groups + ["Total"]
    ]
    table(ROOT / "cost-change.csv", data, save)
