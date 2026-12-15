"""Reconcile the one-off distributor option against the original C53 Home 129k cart."""

import argparse
import csv
import hashlib
import html
import io
import json
from decimal import ROUND_HALF_EVEN
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent.parent
CART = HERE.parent / "precision/estimate.csv"
ORIGINAL = "SN74LVC1G97DBVR"
ALIAS = ORIGINAL + "E4"
GST = D("1.15")


def money(value):
    return value.quantize(D(".01"), rounding=ROUND_HALF_EVEN)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def table(items):
    output = io.StringIO()
    w = csv.DictWriter(output, fieldnames=list(items[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(items)
    return output.getvalue()


def placements(lines):
    mapping = {}
    for row in lines:
        for ref in row["placements"].split():
            assert ref not in mapping, ref
            mapping[ref] = row["order"]
    return mapping


def total(lines):
    return sum(D(r["nzd_incl_gst"]) for r in lines)


def compare(offers):
    assert (
        hashlib.sha256(CART.read_bytes()).hexdigest()
        == "8437affdd4dfc82d6fc0dae0e09fe6384198595f0b85cf4dd67ad4bf47c98269"
    )
    original = read(CART)
    assert total(original) == D("801.52")
    known = {row["mpn"]: row for row in read(BASE / "c49/sourcing/listings.csv")}
    prices = {r["mpn"]: r for r in offers}
    assert len(offers) == len(prices) == len({(r["supplier"], r["sku"]) for r in offers}) == 30
    assert sum(r["evidence"] == "C49 record" for r in offers) == 5
    order = []
    vendors = {"Mouser": [], "element14": []}
    moved = []
    for row in original:
        url = row["source"]
        if row["group"] == "Delivery" and row["order"].startswith("TI parcel"):
            assert row["nzd_incl_gst"] == "32.03" and not row["placements"]
            continue
        if row["group"] == "Delivery" or not url.startswith(
            ("https://nz.element14.com/", "https://nz.mouser.com/", "https://www.ti.com/")
        ):
            order.append(row)
            continue
        code = row["order"]
        mpn = ALIAS if code == ORIGINAL else code
        price = prices.pop(mpn)
        vendor = price["supplier"]
        assert vendor == ("element14" if "element14" in url else "Mouser")
        if mpn == ALIAS:
            assert row["placements"] == "W.U6" and price["sku"] == "595-74LVC1G97DBVRE4"
        if vendor == "element14":
            assert url.endswith("/dp/" + price["sku"]) and price["source"] == url
        if price["evidence"] == "C49 record":
            for key, source in [
                ("unit_nzd_ex_gst", "nzd_ex_gst"),
                ("listed_stock", "stock"),
                ("sku", "code"),
                ("source", "source"),
            ]:
                assert price[key] == known[mpn]["mouser_" + source]
        qty = int(row["paid_qty"])
        minimum = int(price["price_from_qty"])
        assert 0 < minimum <= qty <= int(price["listed_stock"]) and qty % minimum == 0
        assert qty >= len(row["placements"].split())
        unit = D(price["unit_nzd_ex_gst"])
        gross = money(unit * qty * GST)
        if url.startswith("https://www.ti.com/"):
            moved.append(row)
        else:
            assert gross == D(row["nzd_incl_gst"]), code
        vendors[vendor].append(
            dict(
                sku=price["sku"],
                quantity=qty,
                order_mpn=mpn,
                design_mpn=code,
                placements=row["placements"] or "External supply",
                unit_nzd_ex_gst=unit,
                line_nzd_incl_gst=gross,
                evidence=price["evidence"],
                source=price["source"],
            )
        )
        order.append(
            dict(
                row,
                order=mpn,
                currency="NZD",
                unit=str(unit * GST),
                nzd_incl_gst=str(gross),
                source=price["source"],
            )
        )
    assert not prices and len(moved) == 7 and total(moved) == D("21.55")
    before = placements(original)
    after = placements(order)
    assert before["W.U6"] == ORIGINAL and after == dict(before, **{"W.U6": ALIAS})
    assert after["W.U17"] == after["W.U18"] == "TLV9021DCKR"
    assert after["W.R43"] == "RN73H2ATTD1293B25" and after["W.R10"] == "0805W8F1303T5E"
    assert len(after) == 449 and len(order) == len(original) - 1
    amounts = {
        name: sum(r["quantity"] * r["unit_nzd_ex_gst"] for r in lines) for name, lines in vendors.items()
    }
    assert amounts == {"Mouser": D("36.474"), "element14": D("68.580")}
    assert total(order) == D("774.51")
    return order, vendors


def main(save):
    offers = read(HERE / "offers.csv")
    order, vendors = compare(offers)
    outputs = {"estimate.csv": table(order)}
    for name, items in vendors.items():
        outputs[name.lower() + ".csv"] = table(items)
    safe = {
        name: [{k: html.escape(str(v)) for k, v in line.items()} for line in items]
        for name, items in vendors.items()
    }
    for lines in vendors.values():
        for r in lines:
            assert r["source"].startswith(("https://nz.mouser.com/", "https://nz.element14.com/"))
    assert total([r for r in order if r["group"] != "Delivery"]) == D("627.06")
    outputs["review.html"] = (HERE / "form.html.in").read_text().replace("/*DATA*/null", json.dumps(safe))
    for name, text in outputs.items():
        path = HERE / name
        if save:
            path.write_text(text)
        assert path.read_text() == text, name
    print(total(order), len(placements(order)), len(order))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", action="store_true")
    if not __debug__:
        p.error("Enable assertions")
    main(**vars(p.parse_args()))
