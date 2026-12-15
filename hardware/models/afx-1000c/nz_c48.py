"""Compare one-unit element14 NZ orders against C48B Home, preserving the fitted parts."""

import argparse
import itertools
import json
from decimal import ROUND_HALF_EVEN
from decimal import Decimal as D
from pathlib import Path

from c37_shop import table
from c48_cost import breakdown
from home_c48 import BASE, HOME
from verify_c10 import rows

NZ = HOME / "nz"
SHOP = "https://nz.element14.com/"
PSU = "Pi 5.1 V 3 A supply RPI-PSU-4W"
FREIGHT = D("29.90")
FREE = D("66")


def priced(orders, offers):
    """Use placement sets to distinguish owner parts from identical factory-loaded MPNs."""
    prices = {}
    for o in offers:
        code, mpn, refs = o["code"], o["mpn"], o["placements"]
        assert code not in prices and o["source"].startswith(SHOP) and o["source"].endswith("/dp/" + code)
        if mpn == "SC0523":
            assert not refs and code == "3106943"
            (index,) = [i for i, r in enumerate(orders) if r["order"] in (PSU, "SC0523")]
        else:
            assert refs
            (index,) = [i for i, r in enumerate(orders) if r["placements"] == refs and r["order"] == mpn]
        row = orders[index]
        assert row["group"] in ("Power", "Audio")
        minimum, step = int(o["minimum"]), int(o["multiple"])
        assert minimum == step > 0 and len(refs.split()) <= minimum
        unit = D(o["unit_ex_gst"])
        assert unit.is_finite() and unit > 0 and int(o["listed_stock"]) >= minimum
        net = unit * minimum
        gross = (net * D("1.15")).quantize(D(".01"), rounding=ROUND_HALF_EVEN)
        fixed = row["source"].startswith(SHOP)
        if fixed:
            assert row["source"].endswith("/dp/" + code)
        prices[code] = dict(
            index=index, fixed=fixed, net=net, gross=gross, delta=gross - D(row["nzd_incl_gst"]), offer=o
        )
    assert len(set(p["index"] for p in prices.values())) == len(prices)
    assert {p["index"] for p in prices.values() if p["fixed"]} == {
        i for i, r in enumerate(orders) if r["source"].startswith(SHOP) and r["group"] != "Delivery"
    }
    return prices


def choose(prices, buffer=D("1"), eligible=True):
    """Keep each optional purchase whole. Paid delivery remains a candidate."""
    fixed = {c for c, p in prices.items() if p["fixed"]}
    moves = sorted(prices.keys() - fixed)
    assert buffer >= 0 and len(moves) == 10
    for bits in itertools.product((False, True), repeat=len(moves)):
        codes = sorted(fixed | set(itertools.compress(moves, bits)))
        net = sum(prices[c]["net"] for c in codes)
        delivery = D("0.00") if eligible and net >= FREE + buffer else FREIGHT
        difference = sum(prices[c]["delta"] for c in codes) + delivery - FREIGHT
        yield difference, net, delivery, codes


def generate(save=False):
    orders = rows(HOME / "orders.csv")
    original = breakdown(orders)
    references = [r["placements"] for r in orders]
    assert sum(len(r.split()) for r in references) == 443
    assert original.total() == D("820.14")
    prices = priced(orders, rows(NZ / "offers.csv"))
    delta, net, delivery, selected = min(choose(prices))
    assert (delta, net, delivery) == (D("-28.03"), D("67.010"), 0)
    assert min(choose(prices, buffer=D(0)))[:2] == (D("-28.08"), D("66.340"))
    paid = min(choose(prices, eligible=False))
    assert paid[0] == D("-3.44") and paid[2] == FREIGHT
    assert set(paid[3]) == {c for c, p in prices.items() if p["fixed"]} | {"3106943", "2463819"}
    assert min(choose(prices, buffer=D("2"))) == paid
    boms = {"A": rows(BASE / "c47/insert-bom.csv"), "W": rows(HOME / "power-bom.csv")}
    cart = []
    for code in selected:
        p = prices[code]
        o = p["offer"]
        r = orders[p["index"]]
        mpn = o["mpn"]
        if r["placements"]:
            board = r["placements"][0]
            (part,) = [b for b in boms[board] if b["mpn"] == mpn]
            assert sorted(r["placements"].split()) == sorted(
                board + "." + ref for ref in part["refs"].split()
            )
            assert int(part["qty_per_board"]) == len(r["placements"].split())
            assert r["source"].removesuffix(".html").split("/")[-1] == part["supplier_code"]
            part.update(supplier_code=code, source=o["source"])
        cart.append(
            dict(
                code=code,
                qty=o["minimum"],
                mpn=mpn,
                placements=r["placements"],
                net_NZD=p["net"],
                inclusive_NZD=p["gross"],
                previous_NZD=r["nzd_incl_gst"],
                previous_qty=r["paid_qty"],
                previous_source=r["source"],
                source=o["source"],
            )
        )
        r.update(
            order=mpn,
            paid_qty=o["minimum"],
            currency="NZD",
            unit=D(o["unit_ex_gst"]) * D("1.15"),
            nzd_incl_gst=p["gross"],
            source=o["source"],
        )
    (shipping,) = [r for r in orders if r["group"] == "Delivery" and r["source"].startswith(SHOP)]
    assert D(shipping["nzd_incl_gst"]) == FREIGHT
    shipping.update(
        order="element14 NZ standard delivery conditional on eligible NZ$66+ order",
        unit=delivery,
        nzd_incl_gst=delivery,
    )
    totals = breakdown(orders)
    assert [r["placements"] for r in orders] == references
    assert len(cart) == 15 and sum(int(c["qty"]) for c in cart) == 85
    assert sum(c["net_NZD"] for c in cart) == net
    assert totals.total() == original.total() + delta and totals["Delivery"] == D("179.48")
    assert sum(c["inclusive_NZD"] for c in cart) == D("77.06")
    for filename, records in [
        ("orders.csv", orders),
        ("element14.csv", cart),
        ("insert-bom.csv", boms["A"]),
        ("power-bom.csv", boms["W"]),
    ]:
        table(NZ / filename, records, save)
    return dict(
        estimated_NZD=str(totals.total()),
        element14_net_NZD=str(net),
        element14_delivery_NZD=str(delivery),
        threshold_NZD=str(FREE),
        no_discount_fallback_NZD=str(original.total() + paid[0]),
    )


def apply_nz(files):
    """Only replace the purchasing documents within a verified home kit."""
    totals = generate()
    for path in ("c48/orders.csv", "c47/orders.csv", "c46/power-bom.csv", "c47/insert-bom.csv"):
        files[path] = (NZ / Path(path).name).read_bytes()
    for name in ("offers.csv", "element14.csv", "README.md"):
        files["c48h/nz/" + name] = (NZ / name).read_bytes()
    files["c48h/nz/README.md"] = (
        files["c48h/nz/README.md"]
        .replace(b"](orders.csv)", b"](../../c48/orders.csv)")
        .replace(b"](power-bom.csv)", b"](../../c46/power-bom.csv)")
        .replace(b"](insert-bom.csv)", b"](../../c47/insert-bom.csv)")
    )
    checks = json.loads(files["c48/checks.json"])
    assert checks["estimated_NZD"] == "820.14"
    checks.update(estimated_NZD=totals["estimated_NZD"], combined_order=totals)
    files["review/checks.json"] = files["c48/checks.json"] = (json.dumps(checks, indent=2) + "\n").encode()
    notice = (
        b"C48B HOME NZ. Check c48h/nz/README.md before quoting. NZ$792.11 assumes free element14 NZ delivery."
    )
    files["START-HERE.txt"] = notice + b"\n" + files["START-HERE.txt"]
    text = files["c48h/README.md"]
    files["c48h/README.md"] = (
        text.split(b"**NZ$820.14")[0]
        + b"**Engineering hold.** See the [combined order](nz/README.md) for the NZ$792.11 estimate and matching BOMs.\n\n"
        + text[text.index(b"## What to fit") : text.index(b"## How the saving works")]
        + text[text.index(b"## Why the other cheap timer") : text.index(b"## Matched files")]
    )
    files["c48/README.md"] = (
        files["c48/README.md"]
        .replace(
            b"NZ$820.14 estimated including GST and delivery allowances.",
            b"NZ$792.11 estimated with GST and [conditional free element14 NZ delivery](../c48h/nz/README.md).",
        )
        .replace(b"python3 home_c48.py", b"python3 nz_c48.py")
        .replace(b"C48B-HOME.zip", b"C48B-HOME-NZ.zip")
    )
    assert b"820.14" not in files["c48/README.md"] and b"792.11" in files["c48/README.md"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--review", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if not __debug__ or bool(args.review) != bool(args.archive):
        parser.error("Enable assertions and specify both review and archive or neither")
    print(generate(args.save))
    if args.archive:
        from c48_package import assemble

        assemble(args.review, args.archive, home=True, nz=True)
