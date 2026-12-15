"""C22 uses the C21 harness and existing loose-part minimums."""

import json

from c11_costs import FX, TAX, D, cents, totals
from c17_design import write
from c21_build import wire_card
from c21_dc import ROOT as BEFORE
from c22_design import POWER, ROOT
from verify_c10 import rows

NEW = [
    ("W.U4", "TPS63000DRCR", "C24966", 1, "0.8756"),
    ("W.L1", "FXL0420-2R2-M", "C167206", 5, "0.2076"),
    ("W.R18", "TNPW06032K43BEEA", "C2075338", 5, "0.0858"),
]
SHARED = {
    "A.R410": ["W.R17"],
    "A.R412": ["W.R16"],
    "A.C57": ["W.C12", "W.C13", "W.C14", "W.C15", "W.C16"],
    "A.C411": ["W.C17", "W.C18"],
}


def estimate(order):
    data = json.loads(totals(order), parse_float=D)
    for legacy in (
        "max_additional_spend_USD",
        "space_below_650",
        "max_delivery_at_650",
        "max_panel_fab_USD_at_650",
    ):
        del data[legacy]
    (stencil,) = [r["nzd_incl_gst"] for r in order if r["group"] == "Fabrication" and "stencil" in r["order"]]
    target = 650
    data.update(
        target_nzd=target,
        target_is_cap=False,
        estimated_vs_target_nzd=data["total"] - target,
        excluding_power_stencil_before_service_nzd=data["total"] - stencil,
    )
    return json.dumps(data, indent=2, default=float) + "\n"


def generate(save=False):
    def table(name, items):
        path = ROOT / name
        if save:
            write(path, items)
        assert rows(path) == [{k: str(v) for k, v in item.items()} for item in items]

    wires = rows(BEFORE / "wires.csv")
    (supply,) = [r for r in wires if r["signal"] == "STAR5"]
    assert supply["from"] == "W.J3" and supply["pin"] == "1"
    supply["signal"] = "REG5"
    table("wires.csv", wires)
    html = wire_card(wires).replace("C21", "C22").replace("<td>5 V</td>", "<td>REG5</td>")
    if save:
        (ROOT / "wiring.html").write_text(html)
    assert (ROOT / "wiring.html").read_text() == html
    order = rows(BEFORE / "orders.csv")
    for r in order:
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        r["order"] = r["order"].replace("C14 94", "C22 94")
        for anchor, refs in SHARED.items():
            if anchor in r["placements"].split():
                r["placements"] += " " + " ".join(refs)
                if anchor == "A.C411":
                    r["order"] += " including 0805 100n X7R and 100p C0G for W"
                else:
                    assert r["basis"] == "list" and int(r["paid_qty"]) >= len(r["placements"].split())
    for ref, part, code, qty, price in NEW:
        order.append(
            dict(
                group="Power",
                order=part,
                paid_qty=qty,
                currency="USD",
                unit=price,
                basis="list",
                nzd_incl_gst=cents(FX * TAX * D(price) * qty),
                source=f"https://www.lcsc.com/product-detail/{code}.html",
                placements=ref,
            )
        )
    assert sorted(
        ref[2:] for r in order for ref in r["placements"].split() if ref.startswith("W.")
    ) == sorted(p["Reference"] for p in rows(POWER / "bom.csv"))
    order.append(
        dict(
            group="Board service",
            order="Owner reflow and inspection or quoted power board service per service.md",
            paid_qty=1,
            currency="NZD",
            unit=0,
            basis="owner",
            nzd_incl_gst=D("0.00"),
            source="",
            placements="",
        )
    )
    table("orders.csv", order)
    cost = estimate(order)
    if save:
        (ROOT / "cost-check.json").write_text(cost)
    assert (ROOT / "cost-check.json").read_text() == cost
    info = json.loads(cost)
    quotes = rows(BEFORE / "quote.csv")
    quotes.append(
        dict(
            group="Board service",
            estimated_nzd="",
            actual_nzd_incl_gst="",
            supplier_and_evidence="",
            all_lots_verified="",
            include="W reflow, setup, attrition, J1 shell solder and hidden joint inspection. Include any paid A work. Document owner capabilities for zero cost. Reconcile bundled materials, stencil and freight once.",
        )
    )
    for r in quotes:
        r["estimated_nzd"] = f"{info['by_group'][r['group']]:.2f}"
        r["include"] = r["include"].replace("C14 power", "C22 power").replace("94x58", "C22 94x58")
        if r["group"] == "Power":
            r["include"] += " Price U4, L1 and R18. Use the C22 C11 screen."
        if r["group"] == "Fabrication":
            r["include"] += " Omit the power stencil if included under Board service."
        if r["group"] == "Audio":
            r["include"] += " Include the shared loose parts for W.R16/R17 and W.C12-C18."
    table("quote.csv", quotes)
    return info


if __name__ == "__main__":
    print(generate(True))
