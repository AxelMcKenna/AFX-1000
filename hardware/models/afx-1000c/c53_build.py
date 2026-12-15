"""C53 placement and single-unit delivered estimate from the verified C52 purchases."""

import csv
import io
import json
import subprocess
from decimal import Decimal as D

from c50_build import compare, table
from c52_match import BASE, rows
from c52_match import ROOT as OLD

ROOT = BASE / "c53"


def generate(save):
    report = json.loads(
        subprocess.check_output(
            ["/usr/bin/python3", "-c", "import c53_route as p;print(p.json.dumps(p.audit()))"], cwd=BASE
        )
    )
    orient = {r["ref"]: r for r in csv.DictReader(io.StringIO(report["orient"]))}
    cart = rows(OLD / "estimate.csv")
    parts = rows(OLD / "power-smt.csv")
    positions = rows(OLD / "positions.csv")
    gate = rows(OLD / "startup/gate/parts.csv")
    by_ref = {key: r for r in cart for key in r["placements"].split()}
    by_mpn = {r["mpn"]: r for r in parts}
    audio = {r["mpn"]: r for r in rows(BASE / "c47/insert-bom.csv")}
    assert sum(D(r["nzd_incl_gst"]) for r in cart) == D("797.79")
    for item in gate:
        ref, mpn = item["proposal"], item["mpn"]
        purchase = by_ref[item["share_with"]]
        assert purchase["order"] == mpn
        assert item["share_with"] in purchase["placements"].split()
        assert purchase["paid_qty"] == item["present_qty"]
        purchase["placements"] += " W." + ref
        if ref == "U18":
            assert purchase["unit"] == "1.384" and purchase["paid_qty"] == "1"
            purchase.update(
                paid_qty="2",
                nzd_incl_gst=str(compare.cents(2 * D(purchase["unit"]) * compare.FX * compare.GST)),
            )
        if mpn not in by_mpn:
            part = audio[mpn].copy()
            part.update(board="W", refs="", source=purchase["source"])
            if "/dp/" in part["source"]:
                part["supplier_code"] = part["source"].split("/dp/")[-1]
            parts.append(part)
            by_mpn[mpn] = part
        part = by_mpn[mpn]
        part["refs"] = (part["refs"] + " " + ref).strip()
        p = orient[ref]
        positions.append(
            dict(
                board="W",
                ref=ref,
                mpn=mpn,
                side="Top",
                origin_x_mm=p["origin_x"],
                origin_y_mm=p["origin_y"],
                kicad_deg=p["rotation"],
                marked_pad=p["marked_pad"],
                pad_x_mm=p["pad_x"],
                pad_y_mm=p["pad_y"],
                paste_flashes=report["paste"][ref],
            )
        )
    for item in gate:
        purchase = by_ref[item["share_with"]]
        assert int(purchase["paid_qty"]) >= len(purchase["placements"].split()) == int(item["needed"])
    for line in cart:
        line["order"] = line["order"].replace("C51 S2", "C53 S2").replace("U16 U17 and", "U16 U17 U18 and")
        fx = compare.FX * compare.GST if line["currency"] == "USD" else 1
        assert compare.cents(D(line["unit"]) * D(line["paid_qty"]) * fx) == D(line["nzd_incl_gst"])
    total = sum(D(r["nzd_incl_gst"]) for r in cart)
    assert total == D("800.74")
    check_comparison(cart)
    for r in parts + positions:
        r["revision"] = "C53 S2"
        if "refs" in r:
            r["qty_per_board"] = len(r["refs"].split())
    assert sum(r["qty_per_board"] for r in parts) == len(positions) == 106
    for name, records in [("estimate", cart), ("power-smt", parts), ("positions", positions)]:
        file = ROOT / (name + ".csv")
        if save:
            file.write_bytes(table(records))
        assert file.read_bytes() == table(records)
    return dict(**report["meta"], delivered_estimate_NZD=str(total))


def check_comparison(cart):
    """Reconcile each README amount to the original delivered order rows, including minimum buys."""

    def breakdown(order):
        groups = ["Power", "Delivery", "Audio", "Fabrication"]
        totals = [sum(D(r["nzd_incl_gst"]) for r in order if r["group"] == key) for key in groups]
        full = sum(D(r["nzd_incl_gst"]) for r in order)
        return [*totals, full - sum(totals), full]

    columns = [breakdown(rows(BASE / folder / "orders.csv")) for folder in ("c10", "c48")]
    columns.append(breakdown(cart))
    assert [c[-1] for c in columns] == list(map(D, ["637.62", "873.85", "800.74"]))
    doc = (ROOT / "README.md").read_text().split("| NZ$ including GST |", 1)[1]
    lines = doc.splitlines()[2:8]
    for line, (old, industrial, home) in zip(lines, zip(*columns, strict=True), strict=True):
        values = [D(v.strip().strip("*").replace("−", "-")) for v in line.split("|")[2:-1]]
        assert values == [old, industrial, home, home - old], (line, values)
