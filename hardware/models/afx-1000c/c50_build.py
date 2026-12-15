"""Produce a separate C50 power project and quote. Never write to the parent designs."""

import csv
import io
import json
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

from c49.sourcing import compare

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c50"
OLD = BASE / "c46/power"
POP = {
    "R38": ("64.9k 0.1%", "100k 0.1%"),
    "R34": ("6.81k 1%", "10k 0.1%"),
    "C34": ("10u 25V X5R", "4.7u 35V X7R"),
    "U13": ("SN74LVC2G14DCKR", "SN74LVC2G14DCKRG4"),
    "U14": ("TLV803EA29DCKR", "TLV803EA30DCKR"),
}
NOTES = {
    "C1": "Screen effective differential capacitance from 0.90 to 1.10 uF including bias, temperature and aging.",
    "C34": "TDK C2012X7R1V475KT000E. Screen 4.10 to 4.90 uF over operating conditions.",
    "R34": "RUN filter. Verify 0.2% including drift.",
    "U14": "DCK marking 30A. Ground pin 1. Open-drain 3.08 V, 200 ms. MSL 2.",
}
URL = "https://www.lcsc.com/product-detail/C76651.html"


def table(rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


def power():
    files = {}
    for src in OLD.rglob("*"):
        if (
            not src.is_file()
            or src.suffix not in (".kicad_mod", ".kicad_pro", ".kicad_sch", ".kicad_pcb", ".kicad_sym")
            and src.name not in ("sym-lib-table", "fp-lib-table")
        ):
            continue
        data = src.read_bytes()
        if src.suffix in (".kicad_sym", ".kicad_pcb", ".kicad_sch"):
            text = data.decode()
            for ref, (old, new) in POP.items():
                anchor = f'"Reference" "{ref}"' if src.suffix == ".kicad_pcb" else f'C45BW_{ref}"'
                blocks = text.split(anchor)
                assert len(blocks) == (3 if src.suffix == ".kicad_sch" else 2)
                for j in range(1, len(blocks)):
                    snippet = blocks[j]
                    assert f'"Value" "{old}"' in snippet[:700]
                    snippet = snippet.replace(f'"Value" "{old}"', f'"Value" "{new}"', 1)
                    if ref == "C34" and src.suffix == ".kicad_sch" and j == 2:
                        assert "C15850.html" in snippet[:900]
                        snippet = snippet.replace("C15850.html", "C76651.html", 1)
                    blocks[j] = snippet
                text = anchor.join(blocks)
            if src.suffix == ".kicad_sch":
                text = text.replace('(rev "C45BW")', '(rev "C50 on C45B S2")').replace(
                    "Standalone RMX - power", "AFX-1000C power | C50 engineering hold"
                )
            if src.suffix == ".kicad_pcb":
                # Check byte identity of copper, masks, paste, geometry, fonts and silk.
                def mask(s):
                    import re

                    return re.sub(r'\(property "Value" "[^"]*"', "(value)", s)

                assert mask(data.decode()) == mask(text)
            data = text.encode()
        files[src.relative_to(OLD).as_posix()] = data
    parts = json.loads((OLD / "components.json").read_text())
    bom = compare.rows(OLD / "bom.csv")
    for a, b in zip(parts, bom, strict=True):
        ref = a["ref"]
        assert ref == b["Reference"] and a["part"] == b["Part_or_value"]
        if ref in POP:
            assert a["part"] == POP[ref][0]
            a["part"] = b["Part_or_value"] = POP[ref][1]
        if ref in NOTES:
            a["note"] = b["Note"] = NOTES[ref]
        if ref == "C34":
            a["source"] = b["Source"] = URL
    files["components.json"] = (json.dumps(parts, indent=2, ensure_ascii=False) + "\n").encode()
    files["bom.csv"] = table(bom)
    return {"power/" + k: v for k, v in files.items()}


def quote():
    cart = compare.rows(BASE / "c49/orders.csv")
    offers = {r["mpn"]: r for r in compare.rows(compare.HERE / "listings.csv")}
    positions = compare.rows(BASE / "c49/power-positions.csv")
    items = compare.rows(BASE / "c49/power-bom.csv")
    placements = {ref: r for r in items for ref in r["refs"].split()}
    used = {p: r for r in cart for p in r["placements"].split()}
    assert len(used) == sum(len(r["placements"].split()) for r in cart)
    decision = compare.solve()["a30"]
    for key, choice in decision["lines"].items():
        shop, mpn, amount = choice.split()
        row = used[key]
        offer = offers[mpn]
        assert offer["ref"] == key and row["placements"] == key
        ti = shop == "TI"
        row.update(
            order=mpn,
            currency="USD" if ti else "NZD",
            unit=offer["ti_usd"] if ti else amount,
            nzd_incl_gst=amount,
            source=offer["ti_source" if ti else "mouser_source"],
        )
        if key.startswith("W."):
            placements[key[2:]].update(
                mpn=mpn, source=row["source"], supplier_code="" if ti else offer["mouser_code"]
            )
    for row in cart:
        if row["group"] == "Delivery" and row["order"].startswith("TI parcel"):
            row["order"] = "TI parcel for W.U6 U8 U10 U13 U14 U16 U17 and A.U38"
    for old, reuse in (("R34", "R21"), ("C34", "C2")):
        first, second = placements[old], placements[reuse]
        assert first["footprint"] == second["footprint"]
        for field, a, b, ref, container in (
            ("refs", first, second, old, items),
            ("placements", used["W." + old], used["W." + reuse], "W." + old, cart),
        ):
            a[field] = " ".join(x for x in a[field].split() if x != ref)
            b[field] += " " + ref
            if not a[field]:
                assert old == "R34"
                container.remove(a)
    for item in items:
        item["qty_per_board"] = len(item["refs"].split())
        item["revision"] = "C50 on C45B S2"
    mapping = {p: r["mpn"] for r in items for p in r["refs"].split()}
    for part in positions:
        part["revision"] = "C50 on C45B S2"
        part["mpn"] = mapping[part["ref"]]
    assert len(mapping) == len(positions) == sum(r["qty_per_board"] for r in items)
    assert Counter(p for r in cart for p in r["placements"].split()) == Counter(used.keys())
    for row in cart:
        rate = compare.FX * compare.GST if row["currency"] == "USD" else D(1)
        assert compare.cents(rate * D(row["unit"]) * D(row["paid_qty"])) == D(row["nzd_incl_gst"])
        for p in row["placements"].split():
            if p.startswith("W.") and p[2:] in mapping:
                assert mapping[p[2:]] == row["order"]
                assert int(row["paid_qty"]) >= len(row["placements"].split())
    total = sum(D(r["nzd_incl_gst"]) for r in cart)
    assert total == D(decision["total_NZD"]) - D(".23") == D("798.01")
    return {"estimate.csv": table(cart), "power-smt.csv": table(items), "positions.csv": table(positions)}


def generate(save=False):
    files = power() | quote()
    for name, data in files.items():
        path = ROOT / name
        if save:
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(data)
        assert path.read_bytes() == data, name
    return files
