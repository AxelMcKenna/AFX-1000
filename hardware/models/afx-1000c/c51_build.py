"""Combine the C49 home build with C51 power. Preserve all paid pack minima."""

import csv
import io
import json
import subprocess
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

from c50_build import compare, quote, table
from c51_card import draw

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c51"


def generate(save=False):
    check = json.loads(
        subprocess.check_output(
            ["/usr/bin/python3", "-c", 'import c51_route as p;print(p.json.dumps(p.audit(p.BASE/"c51")))'],
            cwd=BASE,
        )
    )
    orient = {r["ref"]: r for r in csv.DictReader(io.StringIO(check["orient"]))}
    data = quote()

    def rows(name):
        return list(csv.DictReader(io.StringIO(data[name].decode())))

    items = rows("power-smt.csv")
    cart = rows("estimate.csv")
    pos = rows("positions.csv")

    def index(rows, field):
        return {k: r for r in rows for k in r[field].split()}

    used = index(cart, "placements")
    parts = index(items, "refs")
    for key, donor in [("R34", "R19"), ("C34", "C10")]:
        for mapping, prefix, field in [(used, "W.", "placements"), (parts, "", "refs")]:
            row = mapping[prefix + key]
            row[field] = " ".join(x for x in row[field].split() if x != prefix + key)
            mapping[prefix + donor][field] += " " + prefix + key
    old = used["W.U14"]
    assert old["placements"] == "W.U14" and old["order"] == "TLV803EA30DCKR"
    cart.remove(old)
    g18 = used["A.U26"]
    g18.update(
        paid_qty="4",
        placements=g18["placements"] + " W.U14",
        nzd_incl_gst=str(compare.cents(4 * D(g18["unit"]) * compare.FX * compare.GST)),
    )
    assert g18["order"] == "TPS3808G18DBVR" and g18["nzd_incl_gst"] == "3.91"
    parts["U14"].update(
        mpn=g18["order"], supplier_code="C129330", source=g18["source"], footprint=parts["U7"]["footprint"]
    )
    for r in cart:
        r["order"] = r["order"].replace("C45B S2", "C51 S2").replace("U13 U14 U16", "U13 U16")
        fx = compare.GST * compare.FX if r["currency"] == "USD" else 1
        assert compare.cents(D(r["unit"]) * D(r["paid_qty"]) * fx) == D(r["nzd_incl_gst"])
    assert Counter(p for r in cart for p in r["placements"].split()) == Counter(used.keys())
    assert sum(D(r["nzd_incl_gst"]) for r in cart) == D("797.79")
    parts = index(items, "refs")
    used = index(cart, "placements")
    for r in items:
        r.update(qty_per_board=len(r["refs"].split()), revision="C51 S2")
    assert sum(r["qty_per_board"] for r in items) == len(parts) == len(pos) == 100
    moved = set()
    for r in pos:
        ref = r["ref"]
        item = used["W." + ref]
        assert item["order"] == parts[ref]["mpn"] and int(item["paid_qty"]) >= len(item["placements"].split())
        r.update(revision="C51 S2", mpn=item["order"])
        a = orient[ref]
        assert a["side"] == "F.Cu" and r["marked_pad"] == a["marked_pad"]
        for key, source in [
            ("origin_x_mm", "origin_x"),
            ("origin_y_mm", "origin_y"),
            ("kicad_deg", "rotation"),
            ("pad_x_mm", "pad_x"),
            ("pad_y_mm", "pad_y"),
        ]:
            if float(r[key]) != float(a[source]):
                moved.add(ref)
            r[key] = a[source]
        if ref == "U14":
            r["paste_flashes"] = "6"
    assert moved == {"C9", "U14", "R34", "C34", "R35"}
    files = {"estimate.csv": table(cart), "power-smt.csv": table(items), "positions.csv": table(pos)}
    files["inspect.svg"] = draw(check["pads"])
    for name, content in files.items():
        if save:
            (ROOT / name).write_bytes(content)
        assert (ROOT / name).read_bytes() == content
    for f in (ROOT / "power").rglob("*"):
        if f.is_file() and (
            f.suffix
            in (".kicad_mod", ".kicad_pro", ".kicad_sym", ".kicad_sch", ".kicad_pcb", ".csv", ".json")
            or f.name in ("sym-lib-table", "fp-lib-table")
        ):
            files[f.relative_to(ROOT).as_posix()] = f.read_bytes()
    return files, check["meta"]
