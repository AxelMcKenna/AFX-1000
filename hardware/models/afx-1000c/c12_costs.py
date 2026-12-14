"""Compare the owner-fitted lever IC with sending all top-side work to assembly."""

import csv
import json

from c11_costs import FX, TAX, D, cents, totals
from c11_costs import lots as previous
from c12_design import BOARDS, ROOT, contract


def lots(owner=True):
    rows = previous()

    def price(r, amt):
        r.update(unit=D(str(amt)), source="", basis="allowance")

    for r in rows:
        ref = r["placements"]
        if ref == "W.U1":
            r["order"] = "TPS259474LRPWR"
            price(r, 3)
        elif ref == "W.Q1 W.F1":
            r["order"] = "AO4409 and two 046602.5NRHF including spare"
            price(r, 2.50)
        elif ref.startswith("W.R1 "):
            r["order"] = (
                "Power resistor and ceramic lots per BOM including CRCW251210R0FKEGHP pair, 8.2 nF C0G and 1.43k 0.1%, plus B340A-13-F"
            )
            r["placements"] += " W.R15 W.D1"
            price(r, 3)
        elif r["order"].startswith("C11 94"):
            r["order"] = r["order"].replace("C11", "C12")
        elif owner:
            if ref == "P.U16":
                r.update(group="Panel", order="AS5600-ASOT loose for owner fitting", paid_qty=1)
                price(r, 1.50)
            elif r["order"] == "Extended feeder":
                r["paid_qty"] -= 1
            elif r["order"] == "SMT joints":
                r["paid_qty"] -= 2 * 8
        if r["currency"] == "USD":
            r["nzd_incl_gst"] = cents(D(str(r["unit"])) * D(str(r["paid_qty"])) * FX * TAX)
    expected = sorted(
        f"{code}.{part['ref']}" for code, name in zip("PAW", BOARDS, strict=True) for part in contract(name)
    )
    assert sorted(ref for row in rows for ref in row["placements"].split()) == expected
    return rows


def summary():
    both = [json.loads(totals(lots(owner))) for owner in (True, False)]
    return {
        **both[0],
        "all_163_factory_nzd": both[1]["total"],
        "all_163_factory_allowances": both[1]["allowances"],
    }


if __name__ == "__main__":
    rows = lots()
    with (ROOT / "orders.csv").open("w") as stream:
        w = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    info = summary()
    (ROOT / "cost-check.json").write_text(json.dumps(info, indent=2) + "\n")
    path = ROOT / "quote.csv"
    with path.open() as f:
        template = list(csv.DictReader(f))
    for row in template:
        row["estimated_nzd"] = f"{info['by_group'][row['group']]:.2f}"
        if row["group"] == "Panel":
            row["include"] = (
                "Loose AS5600-ASOT, controls, displays, RCA, magnet, hardware, overlay, adhesive and 1 kg spool."
            )
        row["include"] = row["include"].replace("163 top", "162 top")
    with path.open("w") as f:
        writer = csv.DictWriter(f, fieldnames=template[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(template)
    for file in ["positions", "assembly-bom"]:
        folder = ROOT / "controller"
        s = (folder / (file + ".csv")).read_text()
        lines = [r for r in s.splitlines(True) if "U16" not in r.split(",")]
        assert len(lines) == len(s.splitlines()) - 1
        (folder / (file + "-owner.csv")).write_text("".join(lines))
