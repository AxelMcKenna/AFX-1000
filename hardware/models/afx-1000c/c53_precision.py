"""Apply a precision R43 to a temporary C53 stack. Keep the original board intact."""

import json
from decimal import Decimal as D

import c52_match as match
from c50_build import table
from c53_build import ROOT

HERE = ROOT / "precision"
KOA = "RN73H2ATTD1293B25"
CODE = "660-RN73H2ATD1293B25"
DATA = "https://www.koaspeer.com/pdfs/RN73H.pdf"
URL = "https://nz.mouser.com/en/ProductDetail/KOA-Speer/RN73H2ATTD1293B25?qs=pJKkPLTLvBimHKawbvhWXw%3D%3D"
OLD = "0805W8F1303T5E"
VALUE = "129k 0.1%"
NOTE = "KOA 129k precision. Do not fit R10 stock. Keep R43 within 0.5% including drift."


def one(rows, key, value):
    (row,) = [r for r in rows if r[key] == value]
    return row


def shopping():
    cart = match.rows(ROOT / "estimate.csv")
    donor = one(cart, "order", OLD)
    assert donor["placements"] == "W.R10 W.R43" and donor["paid_qty"] == "100"
    donor["placements"] = "W.R10"
    parcel = one(cart, "order", "Mouser NZ cut tape parcel")
    assert parcel["nzd_incl_gst"] == "30.00"
    unit = (D("0.677") * D("1.15")).quantize(D("0.01"))
    cart.append(
        dict(
            group="Power",
            order=KOA,
            paid_qty="1",
            currency="NZD",
            unit=str(unit),
            basis="list",
            nzd_incl_gst=str(unit),
            source=URL,
            placements="W.R43",
        )
    )
    assert sum(D(r["nzd_incl_gst"]) for r in cart) == D("801.52")
    parts = match.rows(ROOT / "power-smt.csv")
    old = one(parts, "mpn", OLD)
    assert old["refs"] == "R10 R43"
    old.update(refs="R10", qty_per_board="1")
    parts.append(dict(old, refs="R43", maker="KOA Speer", mpn=KOA, supplier_code=CODE, source=URL))
    positions = match.rows(ROOT / "positions.csv")
    p = one(positions, "ref", "R43")
    assert p["mpn"] == OLD
    p["mpn"] = KOA
    return {"estimate.csv": table(cart), "power-smt.csv": table(parts), "positions.csv": table(positions)}


def power(folder):
    components = json.loads((folder / "components.json").read_text())
    bom = match.rows(folder / "bom.csv")
    for ref in ("R43", "R44", "R45", "R46"):
        part = one(components, "ref", ref)
        line = one(bom, "Reference", ref)
        assert part["note"] == line["Note"]
        if ref == "R43":
            assert part["part"] == line["Part_or_value"] == "130k 1%"
            assert [pin["net"] for pin in part["pins"]] == ["VANA", "START_SENSE"]
            part.update(part=VALUE, note=NOTE, source=DATA)
            line.update(Part_or_value=VALUE, Source=DATA)
        else:
            assert "Check 0.2%" in part["note"]
            part["note"] = part["note"].replace("Check 0.2%", "Check 0.5%")
        line["Note"] = part["note"]
    (folder / "bom.csv").write_bytes(table(bom))
    (folder / "components.json").write_text(json.dumps(components, indent=2) + "\n")

    # KiCad stores R10 and R43 in different orders in the three views.
    for file, anchors in {
        "power.kicad_pcb": ['(property "Reference" "R43"'],
        "power.kicad_sch": ['(symbol "RMX_C53W:C53W_R43"', '(property "Reference" "R43"'],
        "RMX_C53W.kicad_sym": ['(symbol "C53W_R43"'],
    }.items():
        path = folder / file
        original = text = path.read_text()
        for anchor in anchors:
            a, b = text.split(anchor)
            assert '"130k 1%"' in b[:250]
            text = a + anchor + b.replace('"130k 1%"', '"' + VALUE + '"', 1)
        if file.endswith("_pcb"):
            assert text.replace('"' + VALUE + '"', '"130k 1%"') == original
            assert text.count('"130k 1%"') == 1
        if file.endswith("_sch"):
            text = text.replace(
                "R43 SELECT 128.05 TO 130.00k IN SERVICE", "R43 KOA 129k 0.1% / TOTAL ERROR 0.5%"
            ).replace('(rev "C53W")', '(rev "C53W 129k")')
            a, b = text.split('(property "Reference" "R43"')
            text = (
                a
                + '(property "Reference" "R43"'
                + b.replace('(property "Datasheet" ""', f'(property "Datasheet" "{DATA}"', 1)
            )
            assert DATA in text and "128.05 TO" not in text
        path.write_text(text)


def stage(tmp):
    match.stage(tmp, ROOT)
    files = shopping()
    for name, data in files.items():
        ((tmp if name == "estimate.csv" else tmp / "power") / name).write_bytes(data)
    power(tmp / "power")
    boards = match.populate(tmp, ROOT, estimate=tmp / "estimate.csv")
    w = boards["W"]["parts"]
    assert w["R43"]["order"] == KOA and w["R10"]["order"] == OLD
    locator = (
        match.locator(boards).replace("W.R43 · Select", "W.R43 · 129k").replace("C53 Home", "C53 Home · 129k")
    )
    assert "128.05 to 130.00k" not in locator and "W.R43 · 129k" in locator
    files["assembly.html"] = locator.encode()
    return boards, files
