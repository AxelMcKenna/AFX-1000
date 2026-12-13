"""Single DIY unit. All paid board and assembly quantities are charged in full."""

import csv
import json

from c07_costs import FX, TAX, D, cents
from c09_costs import lots as previous
from c10_controller import DEST, ROOT, build

FEE = "https://jlcpcb.com/help/article/pcb-assembly-price"
ASM = 2


def groups():
    with (DEST / "sourcing.csv").open() as f:
        parts = build()
        for item in csv.DictReader(f):
            fitted = [p for p in parts if p["part"] == item["value"]]
            assert fitted
            yield item, fitted


def lots():
    rows = []

    def add(group, label, n, price, source="", refs=(), basis="allowance", currency="USD"):
        price = D(str(price))
        total = cents(price * n * (FX * TAX if currency == "USD" else 1))
        rows.append(
            dict(
                group=group,
                order=label,
                paid_qty=n,
                currency=currency,
                unit=price,
                basis=basis,
                nzd_incl_gst=total,
                source=source,
                placements=" ".join("P." + r for r in refs),
            )
        )

    for row in previous():
        item = row["order"]
        if row["group"] in ["Controller", "Reserve"] or item.startswith(
            ("MPR121", "AS5600", "Seed socket", "B3F", "3 mm", "100 x 100 mm two", "1 m 40")
        ):
            continue
        row["placements"] = " ".join(r for r in row["placements"].split() if r.startswith("A."))
        for prefix, refs in [
            ("Daisy", ["A1"]),
            ("Alps", [f"P{i + 1}" for i in range(10)]),
            ("SM410", [f"DS{i + 1}" for i in range(3)]),
            ("SS12", ["S30", "S31"]),
            ("MSS22", ["S32"]),
            ("SS13", ["S33"]),
        ]:
            if item.startswith(prefix):
                row["placements"] = " ".join("P." + r for r in refs)
        if item.startswith("2.54 mm"):
            row["order"] = "2.54 mm breakaway strips for Seed and insert tails"
        if item.startswith("M3"):
            row["order"] = "30 M3 screws, feet and return bands"
        rows.append(row)
    add("Panel", "6 x 2 mm diametrically magnetised disc", 1, 4, currency="NZD")
    add("Assembly", "Pair of 1x20 female sockets for Seed", 1, 2, currency="NZD")
    add(
        "Assembly",
        "XH 2/4/5/6 vertical headers and matched precrimp leads, one set",
        1,
        10,
        refs=["J2", "J4", "J5", "J6"],
        currency="NZD",
    )
    add(
        "Fabrication",
        "326 x 149 mm two-layer panel, 5 bare copies",
        1,
        25,
        "https://jlcpcb.com/quote",
        [f"E{i + 1}" for i in range(8)],
    )
    joints = feeders = 0
    for part, placements in groups():
        n = len(placements) * ASM
        joints += int(part["joints"]) * n
        feeders += part["class"] == "Extended"
        add(
            "Panel SMT",
            part["part"],
            n,
            part["usd_each"],
            "https://jlcpcb.com/partdetail/" + part["code"],
            [p["ref"] for p in placements],
            "catalogue",
        )
    for title, n, rate in [
        ("Economy single-side setup", 1, 8.18),
        ("Stencil", 1, 1.53),
        ("Extended feeder", feeders, 3.07),
        ("SMT joints", joints, 0.0016),
        ("QFN inspection", ASM * 2, 1.64),
        ("Placement confirmation", 1, 0.45),
    ]:
        add("Panel assembly", title, n, rate, FEE, basis="rate")
    add("Panel assembly", "Component attrition and loading allowance", 1, 2)
    refs = [p for r in rows for p in r["placements"].split()]
    expected = {"P." + p["ref"] for p in build()} | {
        "A." + p["ref"] for p in json.loads((ROOT.parent / "c08/audio/components.json").read_text())
    }
    assert len(refs) == len(expected) and set(refs) == expected, expected.symmetric_difference(refs)
    return rows


def evaluate(rows):
    def subtotal(fn):
        return sum(r["nzd_incl_gst"] for r in rows if fn(r))

    by_group = {g: subtotal(lambda r: r["group"] == g) for g in sorted({r["group"] for r in rows})}
    total = sum(by_group.values())
    margin = 650 - total
    usd = subtotal(lambda r: r["currency"] == "USD")
    estimates = subtotal(lambda r: r["basis"] == "allowance")
    return dict(
        fx=FX,
        gst=TAX - 1,
        panels_assembled=ASM,
        by_group=by_group,
        total=total,
        space_below_650=margin,
        allowances=estimates,
        max_delivery_at_650=margin + by_group["Delivery"],
        max_panel_fab_USD_at_650=((margin / (FX * TAX)) + 25).quantize(D(".01"), rounding="ROUND_DOWN"),
        with_10pct_higher_allowances=cents(total + estimates / 10),
        with_10pct_higher_fx=cents(total + usd / 10),
        with_C09_reserve=total + D("85.42"),
        with_free_filament=total - subtotal(lambda r: r["order"].startswith("eSun")),
    )


if __name__ == "__main__":
    rows = lots()
    with (ROOT / "orders.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with (DEST / "assembly-bom.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for item, p in groups():
            w.writerow(
                [item["part"], ",".join(x["ref"] for x in p), p[0]["footprint"].split(":")[1], item["code"]]
            )
    s = json.dumps(evaluate(rows), indent=2, default=float) + "\n"
    (ROOT / "cost-check.json").write_text(s)
    print(s)
