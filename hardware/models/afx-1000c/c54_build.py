"""Reconcile every C54 position with the combined single-unit NZ cart."""

import csv
import io
import json
import subprocess
from decimal import Decimal as D

from c50_build import compare
from c52_match import BASE, rows
from c53.purchasing import check as shop
from c53_precision import one

ROOT = BASE / "c54"
U = "TPS22953DQCR"
C = "CL21B102KBCNNNC"


def generate(save):
    report = json.loads(
        subprocess.check_output(
            ["/usr/bin/python3", "-c", "import c54_route as p; print(p.json.dumps(p.audit()))"], cwd=BASE
        )
    )
    orient = {r["ref"]: r for r in csv.DictReader(io.StringIO(report["orient"]))}
    cart, vendors = shop.compare(rows(shop.HERE / "offers.csv"))
    assert shop.total(cart) == D("774.51")
    for row in cart:
        row["order"] = row["order"].replace("C53 S2", "C54 S2")
    mouser = rows(shop.HERE / "mouser.csv")
    parts = rows(BASE / "c53/precision/power-smt.csv")
    positions = rows(BASE / "c53/precision/positions.csv")
    for line in parts + positions:
        line["revision"] = "C54 S2"
        if line["mpn"] == shop.ORIGINAL:
            line["mpn"] = shop.ALIAS
            if "refs" in line:
                line.update(
                    supplier_code="595-74LVC1G97DBVRE4", source=one(cart, "order", shop.ALIAS)["source"]
                )
        if "refs" in line:
            if line["mpn"] in {r["order_mpn"] for r in mouser}:
                line.update(
                    source=one(mouser, "order_mpn", line["mpn"])["source"],
                    supplier_code=one(mouser, "order_mpn", line["mpn"])["sku"],
                )
    for ref, donor in (("C40", "C5"), ("C42", "C37")):
        (part,) = [p for p in parts if donor in p["refs"].split()]
        part["refs"] += " " + ref
        part["qty_per_board"] = len(part["refs"].split())
        (item,) = [r for r in cart if "W." + donor in r["placements"].split()]
        item["placements"] += " W." + ref
        assert len(item["placements"].split()) <= int(item["paid_qty"])
    url = "https://nz.mouser.com/c/?q=TPS22953DQCR"
    unit = D("1.86") * shop.GST
    mouser.append(
        dict(
            sku="595-" + U,
            quantity=1,
            order_mpn=U,
            design_mpn=U,
            placements="W.U19",
            unit_nzd_ex_gst="1.86",
            line_nzd_incl_gst=str(shop.money(unit)),
            evidence="Mouser NZ listing 2026-12-16",
            source=url,
        )
    )
    for ref, mpn, maker, code, fp, buy, currency, price, link in [
        ("U19", U, "Texas Instruments", "595-" + U, "RMX_C12:DQC0010A", 1, "NZD", unit, url),
        (
            "C41",
            C,
            "Samsung Electro-Mechanics",
            "C46653",
            "Capacitor_SMD:C_0805_2012Metric",
            20,
            "USD",
            D("0.0088"),
            "https://www.lcsc.com/product-detail/C46653.html",
        ),
    ]:
        tot = shop.money(buy * price * (compare.FX * shop.GST if currency == "USD" else 1))
        cart.append(
            dict(
                group="Power",
                order=mpn,
                paid_qty=buy,
                currency=currency,
                unit=price,
                basis="list",
                nzd_incl_gst=tot,
                source=link,
                placements="W." + ref,
            )
        )
        parts.append(
            dict(
                board="W",
                revision="C54 S2",
                maker=maker,
                mpn=mpn,
                supplier_code=code,
                footprint=fp,
                qty_per_board=1,
                refs=ref,
                source=link,
            )
        )
    byref = shop.placements(cart)
    for ref, count in report["paste"].items():
        p = orient[ref]
        positions.append(
            dict(
                board="W",
                revision="C54 S2",
                ref=ref,
                mpn=byref["W." + ref],
                side="Top",
                origin_x_mm=p["origin_x"],
                origin_y_mm=p["origin_y"],
                kicad_deg=p["rotation"],
                marked_pad=p["marked_pad"],
                pad_x_mm=p["pad_x"],
                pad_y_mm=p["pad_y"],
                paste_flashes=count,
            )
        )
    assert len(positions) == 110 and len(byref) == 453
    total = shop.total(cart)
    assert total == D("777.03"), total
    for name, items in [
        ("power-smt", parts),
        ("positions", positions),
        ("estimate", cart),
        ("mouser", mouser),
    ]:
        path = ROOT / (name + ".csv")
        text = shop.table(items)
        if save:
            path.write_text(text)
        assert path.read_text() == text
    return dict(**report["meta"], delivered_estimate_NZD=str(total), references=len(byref))
