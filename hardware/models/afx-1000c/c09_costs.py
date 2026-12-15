"""C09 complete build, GST on international line items including delivery. No amortisation."""

import csv
import json

from c07_costs import FX, TAX, D, cents
from c07_costs import evaluate as summary
from c08_costs import lots as c08
from c09_controller import ROOT, build


def lots():
    result = []
    controller = {"M." + c["ref"] for c in build()}

    def put(group, name, qty, unit, code="", refs="", url=""):
        basis = "list" if code or url else "allowance"
        price = cents(D(str(unit)) * qty * (FX * TAX if code else 1))
        result.append(
            dict(
                group=group,
                order=name,
                paid_qty=qty,
                currency="USD" if code else "NZD",
                unit=unit,
                basis=basis,
                nzd_incl_gst=price,
                source="https://www.lcsc.com/product-detail/" + code + ".html" if code else url,
                placements=refs,
            )
        )

    def part(item, sku, quantity, unit, *refs):
        put("Controller", item, quantity, unit, sku, " ".join("M." + r for r in refs))

    for row in c08():
        g, d, r = row["group"], row["order"], row["placements"]
        if d.startswith(("Native SDIO", "microSD card")):
            continue
        if d.startswith("Seed socket"):
            row["order"] = d.replace("SD resistors, ", "")
        if g == "Tiles":
            if d.startswith("TLC"):
                part("LP5866RKPR", "C3189476", 1, 2.6002, "U1")
                part("74HC165D,653", "C5613", 5, 0.0974, *["U" + str(i) for i in range(2, 7)])
                part(
                    "4D03WGJ0472T5E arrays, fit eight",
                    "C1980",
                    100,
                    0.0058,
                    *["U" + str(i) for i in range(7, 15)],
                )
                put(
                    "Controller",
                    "Bypass, bulk and bias components",
                    1,
                    5,
                    refs=" ".join(sorted(k for k in controller if k[2] in "CR")),
                )
        elif r == "A.U28":
            put(g, d, 5, 0.1151, "C398355", r)
        elif d.startswith("Radial"):
            groups = [
                ("Rubycon 35YXF47MEFC6.3X11", 5, 0.0846, "C88836", "C413 C414 C433 C434 C54"),
                ("ERS1EM101E11OT 100u 25V", 20, 0.0291, "C112509", "C500 C51"),
                ("RL1E100MC110A00CV0 10u 25V", 20, 0.0216, "C216293", "C410 C412 C430 C432"),
            ]
            remaining = set(r.split())
            for name, n, p, code, refs in groups:
                match = ["A." + z for z in refs.split()]
                remaining.difference_update(match)
                put(g, name, n, p, code, " ".join(match))
            put(
                g, "Low leakage C502 plus X7R, C0G and 1% timing caps", 1, 7, refs=" ".join(sorted(remaining))
            )
        elif d.startswith("10k linear"):
            put(g, "Alps RK09K1130AAU linear 10k vertical flat shaft", 10, 0.6233, "C202373")
        elif d.startswith("Low-current"):
            put(g, "3 mm amber 20 mA LED, fit 72", 80, 0.0229, "C779430")
        elif d.startswith("Common-anode"):
            put(g, "SM410561N common anode digits, fit 3", 5, 0.1718, "C141368")
        elif d.startswith("Release,"):
            put(g, "SS12D07VG4 087, settings and range", 20, 0.0402, "C2939726")
            put(g, "SS13D07VG4, 3 positions for release selection", 20, 0.0373, "C2681578")
            put(g, "MSS22D18G2 DPDT independent bypass poles", 5, 0.10, "C431542")
        elif d.startswith("Isolated RCA"):
            put(g, "AV-5 jacks in insulating printed saddle, fit 4", 5, 0.1373, "C18080")
        elif d.startswith("Printed shell"):
            put(
                g,
                "eSun PLA Basic black 1 kg, complete roll",
                1,
                23.99,
                url="https://www.bits4bots.co.nz/products/esun-pla-basic?variant=45924534190235",
            )
            put(g, "Printed adhesive legends and clear overlay", 1, 2)
            put(g, "Bonding adhesive and strain relief for printed saddles and seam", 1, 4)
        elif d.startswith("Fasteners"):
            put(g, "M3 screws for lids and boards, feet and return bands", 1, 8)
        elif g == "Fabrication" and "tile" in d:
            row["order"] = "100 x 100 mm two-layer matrix board, 5 copies, use 1"
            result.append(row)
        elif d.startswith("Cuttable"):
            put(
                g,
                "2.54 mm 40-way headers for board terminations, soldered tails",
                5,
                0.1656,
                "C2337",
                " ".join(k for k in r.split() if k.startswith("A."))
                + " "
                + " ".join(sorted(k for k in controller if k.startswith("M.J"))),
            )
        elif d.startswith("Shielded"):
            put(g, "1 m 40-way ribbon split into stranded point wiring", 1, 6)
            put(g, "Shielded audio pairs and heavier power wire", 1, 9)
            put(g, "VBUS-blocked service lead", 1, 7)
        else:
            result.append(row)
    refs = [k for row in result for k in row["placements"].split()]
    expected = controller | {
        "A." + p["ref"] for p in json.loads((ROOT.parent / "c08/audio/components.json").read_text())
    }
    assert len(refs) == len(expected) and set(refs) == expected
    return result


def evaluate(rows):
    x = summary(rows)
    x.pop("space_below_900")
    x.pop("remaining_after_parts_excluding_freight_and_reserve")
    total = D(str(x["total"]))
    x.update(
        saved_vs_C08=float(D("785.54") - total),
        space_below_650=float(650 - total),
        before_delivery_and_reserve=float(total - D("202.87")),
        max_delivery_with_reserve=float(650 - total + D("117.45")),
        with_four_layer_controller=float(total + D("17.09")),
    )
    spool = next(D(str(r["nzd_incl_gst"])) for r in rows if r["order"].startswith("eSun"))
    x["with_free_filament"] = float(total - spool)
    return x


if __name__ == "__main__":
    root, rows = ROOT, lots()
    with (root / "orders.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    s = json.dumps(evaluate(rows), indent=2) + "\n"
    (root / "cost-check.json").write_text(s)
    print(s)
