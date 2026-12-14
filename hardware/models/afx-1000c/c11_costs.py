"""One paid DIY build including minimum lots. No credit for unused panels."""

import csv
import json

from c10_costs import FX, TAX, D, cents, evaluate
from c10_costs import lots as previous
from c11_power import ROOT, build


def lots():
    rows = previous()
    legacy = [r for r in rows if r["order"].startswith("USB-C sink,")]
    assert len(legacy) == 1
    rows.remove(legacy[0])
    parts = {p["ref"]: p["part"] for p in build()}
    for r in rows:
        if r["order"].startswith("Pololu"):
            r["placements"] = "W.A1"

    def add(item, refs, price, qty=1, code=None):
        price = D(str(price))
        rows.append(
            dict(
                group="Power" if refs else "Fabrication",
                order=item,
                paid_qty=qty,
                currency="USD",
                unit=price,
                basis="catalogue" if code else "allowance",
                nzd_incl_gst=cents(price * qty * FX * TAX),
                source="https://jlcpcb.com/partdetail/" + code if code else "",
                placements=" ".join("W." + x for x in refs.split()),
            )
        )

    for ref, code, price in [
        ("J1", "C3151650", ".9966"),
        ("SW1", "C221662", ".9556"),
        ("U1", "C524777", ".2412"),
        ("U2", "C55266", ".5426"),
        ("U3", "C350560", ".2267"),
    ]:
        add(parts[ref], ref, price, code=code)
    add("C11 94 x 58 mm 2-layer 1 oz lot of five, use one", "", 2)
    add("AO4409 and 2.5 A fuse including spare fuse", "Q1 F1", 1.5)
    add(
        "Resistor and ceramic lots including two pulse rated 2512 and C0G CT",
        " ".join([f"R{i}" for i in range(1, 15)] + [f"C{i}" for i in (1, 2, 3, 4, 5, 6, 9, 10, 11)]),
        2.25,
    )
    add("47u 10V, 220u 50V and inline 470u 10V at panel", "C7 C8", 1.8)
    add("Carrier XH4 and PH2/3 headers, mating housings, leads and four M3 screws", "J3 J4 J24", 3.5)
    add("Power paste mini stencil for owner reflow", "", 2)
    refs = [ref[2:] for r in rows for ref in r["placements"].split() if ref.startswith("W.")]
    assert sorted(refs) == sorted(parts)
    return rows


def totals(rows):
    t = evaluate(rows)
    t.pop("with_C09_reserve")
    t["max_additional_spend_USD"] = (t["space_below_650"] / FX / TAX).quantize(
        D(".01"), rounding="ROUND_DOWN"
    )
    return json.dumps(t, indent=2, default=float) + "\n"


if __name__ == "__main__":
    rows = lots()
    with (ROOT / "orders.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (ROOT / "cost-check.json").write_text(totals(rows))
    print(totals(rows))
