"""Build a C49 one-unit NZD quote workbook from the checked order sheets."""

import argparse
import csv
import datetime
import hashlib
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
SUPPLIERS = {
    "nz.element14.com": "element14",
    "nz.mouser.com": "Mouser",
    "www.ti.com": "TI",
    "jlcpcb.com": "JLCPCB",
    "www.lcsc.com": "LCSC",
    "daisy.audio": "Daisy",
    "www.pololu.com": "Pololu",
    "www.bits4bots.co.nz": "Bits4Bots",
    "": "Other",
}
MONEY = "#,##0.00;(#,##0.00);0.00"


def source_id():
    digest = hashlib.sha256()
    for name in ("c10/orders.csv", "c48/orders.csv", "c49/orders.csv", "c49/element14.csv", "c49_costs.py"):
        # Make source identity insensitive to checkout line endings.
        digest.update(name.encode() + b"\0")
        digest.update((BASE / name).read_text(encoding="utf-8").encode() + b"\0")
    return "C49 quote inputs SHA256 " + digest.hexdigest()


def verify_book(file):
    with ZipFile(file) as wb:
        assert wb.testzip() is None
        meta = ET.fromstring(wb.read("docProps/core.xml"))
        assert meta.findtext("{http://purl.org/dc/elements/1.1/}description") == source_id(), (
            "Rebuild c49/costs.xlsx from current inputs"
        )
        ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
        sheet = ET.fromstring(wb.read("xl/worksheets/sheet1.xml"))
        for cell, value in zip(
            "BCDEFG", ["637.62", "873.85", "792.03", "154.41", "-81.82", "792.03"], strict=True
        ):
            field = sheet.find(f".//{ns}c[@r='{cell}14']")
            assert field.find(ns + "f") is not None and D(field.findtext(ns + "v")) == D(value), cell


def read(file):
    with (BASE / file).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def supplier(r):
    if r["group"] in ("Fabrication", "Panel assembly"):
        return "JLCPCB"
    return SUPPLIERS[urlsplit(r["source"]).netloc]


def costs():
    totals = []
    for rev, expected in (("c10", "637.62"), ("c48", "873.85"), ("c49", "792.03")):
        data = read(rev + "/orders.csv")
        groups = Counter()
        for r in data:
            assert r["currency"] in ("NZD", "USD")
            rate = D(1) if r["currency"] == "NZD" else D("1.856944") * D("1.15")
            actual = D(r["nzd_incl_gst"])
            assert abs(actual - rate * D(r["unit"]) * D(r["paid_qty"])) <= D(".005")
            groups[r["group"]] += actual
        assert groups.total() == D(expected)
        totals.append(groups)
    items = [r for r in data if r["group"] != "Delivery"]
    fees = {r["order"].split()[0]: D(r["nzd_incl_gst"]) for r in data if r["group"] == "Delivery"}
    assert len(data) - len(items) == len(fees) == 4
    assert fees == {"Mouser": D(30), "element14": 0, "TI": D("32.03"), "Base": D("117.45")}
    assert sum(D(r["nzd_incl_gst"]) for r in items if r["basis"] == "allowance") == D("153.72")
    cart = read("c49/element14.csv")
    by_url = {r["source"]: r for r in cart}
    assert len(cart) == len(by_url) == 16
    assert set(by_url) == {r["source"] for r in items if supplier(r) == "element14"}
    assert sum(D(r["net_NZD"]) for r in cart) == D("68.58")
    for r in items:
        if r["source"] in by_url:
            line = by_url[r["source"]]
            assert (line["qty"], line["mpn"], line["placements"], D(line["inclusive_NZD"])) == (
                r["paid_qty"],
                r["order"],
                r["placements"],
                D(r["nzd_incl_gst"]),
            )
    ordered = list(SUPPLIERS.values())
    return (
        sorted(items, key=lambda r: (ordered.index(supplier(r)), r["group"], r["order"])),
        totals,
        fees,
        by_url,
    )


def build(file):
    import xlsxwriter

    items, totals, fees, cart = costs()
    with xlsxwriter.Workbook(file, {"strings_to_urls": False, "strings_to_formulas": False}) as wb:
        wb.set_properties(
            {
                "comments": source_id(),
                "title": "AFX-1000C • C49 Home NZ | One DIY unit",
                "created": datetime.datetime(2026, 12, 16),
            }
        )

        def style(**kwargs):
            return wb.add_format(dict(font_name="Calibri", font_size=11, valign="vcenter", **kwargs))

        navy = "#143447"
        teal = "#00695F"
        head = style(bold=True, bg_color=navy, font_color="white")
        col = style(bold=True, bg_color=teal, font_color="white")
        note = style(text_wrap=True, bg_color="#EEF4F6", font_color=navy)
        warn = style(text_wrap=True, bg_color="#FFF0E2", font_color="#963F11", bold=True)
        amount = style(num_format=MONEY)
        net = style(num_format="0.000")
        total = style(num_format=MONEY, bg_color=navy, font_color="white", bold=True)
        blue = style(num_format=MONEY, bg_color="#DEF0FF", font_color="#15499F")
        link = style(font_color="#15499F", underline=1, align="center")
        center = style(align="center")
        pooled = style(align="center", font_color=navy, bg_color="#EEF4F6")
        pending = style(num_format=MONEY, align="right")

        def sheet(name, widths, title, guide, labels):
            s = wb.add_worksheet(name)
            s.hide_gridlines(2)
            s.set_landscape()
            s.set_paper(9)
            s.set_default_row(21)
            s.set_margins(0.3, 0.3, 0.45, 0.45)
            s.fit_to_pages(1, 0 if name == "Parts" else 1)
            s.repeat_rows(0, 2)
            s.freeze_panes(3, 1)
            s.set_footer("&LAFX-1000C     /     C49    •    Estimate only&R&P  /  &N")
            for i, w in enumerate(widths):
                s.set_column(i, i, w)
            assert len(widths) == len(labels)
            s.merge_range(0, 0, 0, len(widths) - 1, title, head)
            s.set_tab_color(navy if name == "Comparison" else teal)
            s.set_row(0, 30)
            s.merge_range(1, 0, 1, len(widths) - 1, guide, note)
            s.set_row(1, 35)
            s.write_row(2, 0, labels, col)
            return s

        def entry(s, cell):
            s.write_blank(cell, None, blue)
            s.data_validation(
                cell,
                {
                    "validate": "decimal",
                    "criteria": ">=",
                    "value": 0,
                    "error_title": "Check the quote",
                    "error_message": "Use a non-negative line total in NZD including GST.",
                },
            )

        def quoted(cell, default):
            # A malformed pasted quote must not silently count as a zero or a price reduction.
            return f"IF(ISBLANK({cell}),{default},IF(AND(ISNUMBER({cell}),{cell}>=0),ROUND({cell},2),NA()))"

        def formula(s, cell, expr, value, fmt=amount):
            s.write_formula(cell, "=" + expr, fmt, float(value))

        def msg(s, n, last, txt, fmt=note, h=32):
            s.merge_range(f"A{n}:{last}{n}", txt, fmt)
            s.set_row(n - 1, h)

        main = sheet(
            "Comparison",
            [26, 15, 15, 15, 17, 17, 17],
            "AFX-1000C    /    ONE DIY UNIT     •     NZD INCLUDING GST AND DELIVERY",
            "C49 Home NZ is the current estimate. C10 and C48B are historical comparisons. Enter replacement line totals on Parts and delivery charges on Freight. Blue cells accept NZD including GST.",
            ["Category", "C10", "C48B", "C49", "C49 − C10", "C49 − C48B", "Adjusted C49"],
        )
        ship = sheet(
            "Freight",
            [20, 15, 16, 15, 16, 17, 20],
            "02    /    SUPPLIER AND DELIVERY ESTIMATES     •     NZD INCLUDING GST",
            "Enter the full freight including fees and tax in blue. Sum multiple parcels for one supplier. Enter 0 for confirmed free or combined delivery. Leave unknown charges blank.",
            [
                "Supplier",
                "Parts",
                "Adjusted parts",
                "Est. freight",
                "Quote freight",
                "Used freight",
                "Parts + freight",
            ],
        )
        parts = sheet(
            "Parts",
            [14, 18, 48, 8, 12, 12, 13, 13, 13, 29, 13],
            "03    /    PARTS AND SERVICES     •     ONE UNIT INCLUDING MINIMUM LOTS",
            "Enter the total for the entire paid lot including GST, excluding delivery. Clear an entry to restore the estimate. Use Freight for all shipping. Quote the exact part and quantity shown. All totals in NZD.",
            [
                "Supplier",
                "Category",
                "Part or service",
                "Qty",
                "Basis",
                "Estimate",
                "Quote",
                "Adjusted",
                "Source",
                "References",
                "e14 ex GST",
            ],
        )
        by_shop = Counter()
        for n, r in enumerate(items, 4):
            shop = supplier(r)
            base = D(r["nzd_incl_gst"])
            by_shop[shop] += base
            parts.write_row(f"A{n}", [shop, r["group"]])
            parts.write(f"C{n}", r["order"], note)
            parts.write(f"D{n}", int(r["paid_qty"]), center)
            parts.write(f"E{n}", r["basis"], warn if r["basis"] == "allowance" else None)
            parts.write(f"F{n}", float(base), amount)
            entry(parts, f"G{n}")
            formula(parts, f"H{n}", quoted(f"G{n}", f"F{n}"), base)
            parts.write(f"J{n}", r["placements"], note)
            if r["placements"]:
                parts.write_comment(f"J{n}", r["placements"], {"width": 380, "height": 190})
            parts.set_row(
                n - 1,
                max(31, 15 * (1 + len(r["order"]) // 40), min(375, 15 * (1 + len(r["placements"]) // 22))),
            )
            if r["source"]:
                line = cart.get(r["source"], {})
                parts.write_url(f"I{n}", r["source"], link, line.get("code", "Open"))
                if line:
                    value = line["net_NZD"]
                    formula(parts, f"K{n}", f"IF(ISBLANK(G{n}),{value},H{n}/1.15)", value, net)
        end = len(items) + 3
        parts.autofilter(f"A3:K{end}")

        def column(letter):
            return f"Parts!${letter}$4:${letter}${end}"

        names = list(SUPPLIERS.values())
        assert list(by_shop) == names and len(names) == 9
        assert names[:3] == ["element14", "Mouser", "TI"]
        assert by_shop["Mouser"] == D("4.97") and by_shop["TI"] == D("23.21")
        assert by_shop.total() == D("612.55")
        assert len(items) == 165
        for n, shop in enumerate(names, 4):
            ship.write(f"A{n}", shop)
            for k, j in [("B", "F"), ("C", "H")]:
                formula(ship, f"{k}{n}", f"SUMIF({column('A')},A{n},{column(j)})", by_shop[shop])
            entry(ship, f"E{n}")
            if shop in fees:
                ship.write(f"D{n}", float(fees[shop]), amount)
                default = "IF(B18>=66,0,29.90)" if shop == "element14" else f"D{n}"
                formula(ship, f"F{n}", quoted(f"E{n}", default), fees[shop])
                formula(ship, f"G{n}", f"C{n}+F{n}", by_shop[shop] + fees[shop])
            else:
                ship.write(f"D{n}", "Pooled", pooled)
                formula(ship, f"F{n}", quoted(f"E{n}", 0), 0)
                ship.write_formula(f"G{n}", f'=IF(ISBLANK(E{n}),"Pending",C{n}+F{n})', pending, "Pending")
        ship.write("A13", "Pool balance", head)
        for cell in ("B13", "C13", "E13", "G13", "E14"):
            ship.write_blank(cell, None, head)
        ship.write("D13", float(fees["Base"]), amount)
        formula(ship, "F13", "IF(COUNT(E7:E12)=6,0,MAX(0,D13-SUM(F7:F12)))", fees["Base"])
        ship.write("A14", "Total", head)
        for k, v in [
            ("B", by_shop.total()),
            ("C", by_shop.total()),
            ("D", sum(fees.values())),
            ("F", sum(fees.values())),
            ("G", totals[2].total()),
        ]:
            formula(ship, k + "14", f"SUM({k}4:{k}13)" if k != "G" else "C14+F14", v, total)
        msg(
            ship,
            15,
            "G",
            "Rows 7–12 share NZ$117.45. Until all six charges are entered, the pool stays at least NZ$117.45. Partial quotes consume the pool first. Once all six are entered the actual sum replaces it.",
        )
        msg(
            ship,
            16,
            "G",
            "JLCPCB includes the three board lots, stencil and panel assembly. Other includes unassigned hardware, assembly supplies and owner work. If a source changes, allocate its freight exactly once.",
        )
        ship.write_row(
            "A17",
            ["element14", "Net spend", "Threshold", "Margin", "Freight used", "Quotes in pool", "Pool size"],
            col,
        )
        ship.write("A18", "Ex GST test")
        formula(ship, "B18", f"ROUND(SUM({column('K')}),6)", 68.58, net)
        ship.write("C18", 66, amount)
        formula(ship, "D18", "B18-C18", 2.58, net)
        formula(ship, "E18", "F4", 0)
        ship.write_formula("F18", "=COUNT(E7:E12)", None, 0)
        ship.write("G18", 6)
        msg(
            ship,
            19,
            "G",
            "Eligible element14 delivery is modelled at NZ$0 from NZ$66 before GST, otherwise NZ$29.90. An explicit quote in E4 overrides this. Check the actual subtotal and eligibility at checkout.",
            warn,
        )
        msg(
            ship,
            20,
            "G",
            "Mouser carries W.R6, W.R14 and A.D24. To eliminate its parcel, all three exact parts including replacement freight must cost less than NZ$34.97 combined to save money at baseline.",
        )
        msg(
            ship,
            21,
            "G",
            "If moving all three to a combined order, update the three Parts rows, set Mouser delivery to zero and include any extra shipment in the receiving supplier’s freight. Supplier names retain the original grouping.",
        )
        groups = sorted(totals[2], key=lambda name: totals[0][name] - totals[2][name])
        assert len(groups) == 10 and set().union(*totals) == set(groups)
        for n, g in enumerate(groups, 4):
            main.write(f"A{n}", g)
            a, b, c = (v[g] for v in totals)
            main.write_row(f"B{n}", [float(a), float(b), float(c)], amount)
            formula(main, f"E{n}", f"D{n}-B{n}", c - a)
            formula(main, f"F{n}", f"D{n}-C{n}", c - b)
            expr = "Freight!F14" if g == "Delivery" else f"SUMIF({column('B')},A{n},{column('H')})"
            formula(main, f"G{n}", expr, c)
        main.write("A14", "Delivered total", head)
        for k, value in zip("BCDEFG", [637.62, 873.85, 792.03, 154.41, -81.82, 792.03], strict=True):
            formula(main, k + "14", f"SUM({k}4:{k}13)", value, total)
        main.write_row(
            "A16",
            [
                "Adjusted vs C10",
                "vs NZ$650",
                "Parts",
                "Delivery",
                "Total check",
                "Lot quotes",
                "Freight quotes",
            ],
            col,
        )
        for k, expr, value in [
            ("A", "G14-B14", 154.41),
            ("B", "G14-650", 142.03),
            ("C", "Freight!C14", 612.55),
            ("D", "Freight!F14", 179.48),
            ("E", "ROUND(G14-Freight!G14,2)", 0),
        ]:
            formula(main, k + "17", expr, value)
        main.conditional_format("E17", {"type": "cell", "criteria": "!=", "value": 0, "format": warn})
        main.write_formula("F17", f"=COUNT({column('G')})", None, 0)
        main.write_formula("G17", "=COUNT(Freight!E4:E12)", None, 0)
        msg(
            main,
            18,
            "G",
            "NZ$333.20 is provisional in the original C49 estimate, including NZ$179.48 delivery and NZ$153.72 for fabrication, consumables and other allowances. The total check should be zero.",
            warn,
        )
        msg(
            main,
            19,
            "G",
            "C10 allowed NZ$24 for the power input, switch and protection. Later boards added fault detection and bypass circuitry. The C48B industrial timer alone was NZ$66.27. C49 uses the NZ$12.56 commercial grade within its 0–70 °C rating.",
        )
        msg(
            main,
            20,
            "G",
            "Estimates use NZ$1.856944 per US dollar and 15% GST on USD prices. NZD lines already include GST. Free printer access, paid filament and owner assembly are assumed. Tools, professional inspection and rework are extra.",
        )
        msg(
            main,
            21,
            "G",
            "Engineering hold    /    C49 Home NZ    •    16 December 2026 NZDT    /    No order placed. Verify stock, actual GST, delivery and service charges before relying on any estimate.",
            warn,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    if not __debug__ or args.file.exists() or args.file.suffix != ".xlsx":
        parser.error("Enable assertions and supply a new .xlsx path")
    build(args.file)
    verify_book(args.file)
