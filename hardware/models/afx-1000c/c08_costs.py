"""One complete C08 order, including surplus boards, delivery and GST."""

import csv
import json

from c07_costs import FX, TAX, D, cents
from c07_costs import evaluate as totals
from c07_costs import lots as prior
from c08 import ROOT, audio, panel


def lots():
    rows = []

    def order(group, desc, qty, unit, src="", basis="allowance", placements="", currency="USD"):
        price = cents(qty * D(str(unit)) * (FX * TAX if currency == "USD" else 1))
        rows.append(
            dict(
                group=group,
                order=desc,
                paid_qty=qty,
                currency=currency,
                unit=unit,
                basis=basis,
                nzd_incl_gst=price,
                source=src,
                placements=placements,
            )
        )

    def lcsc(group, desc, qty, unit, sku, refs):
        order(group, desc, qty, unit, "https://www.lcsc.com/product-detail/" + sku + ".html", "list", refs)

    for r in prior():
        group, desc, refs = r["group"], r["order"], r["placements"]
        if group == "Power":
            if desc.startswith("24 V"):
                order(
                    group,
                    "Pi 5.1 V 3 A supply RPI-PSU-4W",
                    1,
                    19.50,
                    "https://www.pishop.nz/RPI-PSU-4W/",
                    "list",
                    currency="NZD",
                )
                order(
                    group, "Pololu U3V9F24 24 V boost", 1, 4.75, "https://www.pololu.com/product/5588", "list"
                )
                order(
                    group,
                    "USB-C sink, DC switch, fuses, current limiter, reverse block, filters and bulk",
                    1,
                    24,
                    currency="NZD",
                )
        elif group == "Fabrication" and "tile" in desc:
            order(group, "80 x 64 mm 2-layer tile, 5 boards, use 4", 1, 6, "https://jlcpcb.com/")
        elif refs == "A.U29":
            lcsc(group, desc, 1, 1.2795, "C1849431", refs)
        elif desc.startswith("G6K"):
            lcsc(group, "G6K-2F-Y DC5 BY OMZ/C", 2, 1.5399, "C231389", refs)
        elif desc.startswith("TPS3808"):
            lcsc(group, "TPS3808G33DBVR", 2, 0.5369, "C43698", "A.U25 A.U27")
            order(group, "TPS3808G01DBVR", 2, 4, placements="A.U26 A.U33", currency="NZD")
            order(group, "TPS3808G25DBVR", 1, 4, placements="A.U32", currency="NZD")
        elif desc.startswith("MCP23017"):
            lcsc(group, desc, 3, 1.7445, "C47023", refs)
        elif desc.startswith("B3F"):
            lcsc(group, desc, 30, 0.1004, "C93157", refs)
        else:
            if desc.startswith("Resistor lot"):
                r["placements"] += " A.R57 A.R58"
            rows.append(r)
    fitted = [ref for r in rows for ref in r["placements"].split()]
    expected = ["A." + p["ref"] for p in audio()] + [
        f"T{i}." + p["ref"] for i in range(4) for p in panel() if i != 3 or p["ref"] != "U2"
    ]
    assert sorted(fitted) == sorted(expected) and len(set(fitted)) == 158
    return rows


def evaluate(rows):
    result = totals(rows)
    result["saved_vs_C07"] = float(D(str(totals(prior())["total"])) - D(str(result["total"])))
    result["space_below_800"] = float(800 - D(str(result["total"])))
    return result


if __name__ == "__main__":
    rows = lots()
    with (ROOT / "orders.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    result = json.dumps(evaluate(rows), indent=2) + "\n"
    (ROOT / "cost-check.json").write_text(result)
    print(result)
