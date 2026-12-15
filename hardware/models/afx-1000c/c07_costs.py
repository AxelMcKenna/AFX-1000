"""Whole orders for one C07. Never amortise a minimum order over spare units."""

import csv
import json
from collections import defaultdict
from decimal import ROUND_HALF_UP
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "c07"
FX = D("1.856944")
TAX = D("1.15")


def cents(v):
    return v.quantize(D(".01"), rounding=ROUND_HALF_UP)


def lots():
    rows = []
    refs = {}
    for board, copies in [("audio", 1), ("tile", 4)]:
        for c in json.loads((ROOT / board / "components.json").read_text()):
            for i in range(copies):
                if i == 3 and c["ref"] == "U2":
                    continue
                refs[("A" if board == "audio" else f"T{i}") + "." + c["ref"]] = c

    def add(group, description, qty, price, src="", basis="allowance", match="", currency="NZD"):
        scope = []
        if match:
            scope = [k for k, v in refs.items() if (match(k, v) if callable(match) else k in match.split())]
            assert scope and (qty == 1 or qty >= len(scope)), (description, scope)
            for k in scope:
                refs.pop(k)
        cost = cents(D(str(price)) * qty * (FX * TAX if currency == "USD" else 1))
        rows.append(
            dict(
                group=group,
                order=description,
                paid_qty=qty,
                currency=currency,
                unit=price,
                basis=basis,
                nzd_incl_gst=cost,
                source=src,
                placements=" ".join(scope),
            )
        )

    def usd(*args, **kw):
        add(*args, **kw, currency="USD")

    usd("Core", "Daisy Seed3 65 MB option", 1, 34.99, "https://daisy.audio/products/seed3", "list")
    usd("Core", "MPR121 breakout 1982", 1, 7.95, "https://www.adafruit.com/product/1982", "list")
    usd("Core", "Native SDIO breakout 4682", 1, 3.50, "https://www.adafruit.com/product/4682", "list")
    add("Core", "microSD card", 1, 8)
    add("Core", "AS5600 breakout and diametric magnet", 1, 13)
    add("Core", "Seed socket, perfboard, local bypass, pull-ups, SD resistors, pot RCs, copper foil", 1, 16)
    usd(
        "Audio",
        "OPA1656IDR",
        1,
        2.931,
        "https://www.ti.com/product/OPA1656/part-details/OPA1656IDR",
        "project list",
        "A.U29",
    )
    add("Audio", "TLV9062IDR", 1, 4, match="A.U28")
    add("Audio", "G5V-2 DC5", 1, 6.45, "hardware/budget/shopping-list.csv", "project list", "A.K1")
    usd("Audio", "G6K-2F-Y DC5", 2, 3, match="A.K2 A.K3")
    add("Audio", "TPS3435AFACADDFRQ1", 1, 5.84, "hardware/budget/shopping-list.csv", "project list", "A.U21")
    add("Audio", "TPS3808 supervisors, four variants", 5, 4, match="A.U25 A.U26 A.U27 A.U32 A.U33")
    add("Audio", "Logic IC set", 1, 6, match="A.U22 A.U23 A.U24 A.U35")
    add(
        "Audio",
        "F1, TVS, Schottkys, FETs",
        1,
        9,
        match=lambda k, v: k.startswith("A.") and v["ref"][0] in "FDQ",
    )
    add("Audio", "Resistor lot including 0.1% ratios", 1, 11, match=lambda k, v: k.startswith("A.R"))
    add(
        "Audio", "Radial and ceramic caps including C0G timing", 1, 19, match=lambda k, v: k.startswith("A.C")
    )
    usd(
        "Tiles",
        "TLC5947DAPR",
        4,
        3.995,
        "https://www.ti.com/product/TLC5947/part-details/TLC5947DAPR",
        "project list",
        lambda k, v: k.endswith(".U1"),
    )
    add("Tiles", "MCP23017-E/SO", 3, 5, match=lambda k, v: k.endswith(".U2"))
    add("Tiles", "Tile resistors and capacitors", 1, 5, match=lambda k, v: v["ref"][0] in "RC")
    usd("Panel", "B3F-1000 switches, fit 29", 30, 0.1004, "C06 purchase.csv C93157", "project tier")
    add(
        "Panel",
        "10k linear pots, printed knobs",
        10,
        2.50,
        "https://surplustronics.co.nz/categories/198-potentiometers-trimpots",
        "project list",
    )
    add("Panel", "Low-current LEDs, fit 72 including ring indicators", 100, 0.08)
    add("Panel", "Common-anode digits including decimal points", 3, 1.75)
    add("Panel", "Release, settings, range, DPDT bypass switches", 1, 14)
    add("Panel", "Isolated RCA sockets", 4, 3.50)
    add("Panel", "Printed shell, knobs, button caps, diffusers, legends, printing waste", 1, 40)
    add("Panel", "Fasteners, spacers, feet, lever spring and pivot", 1, 18)
    add("Power", "24 V 1.5 A isolated NZ supply incl mains lead, GST36A24-P1J candidate", 1, 49)
    usd("Power", "D24V22F5 5 V regulator", 1, 26.95, "https://www.pololu.com/product/2858", "list")
    add("Power", "DC inlet, switch, fuses, protection, branch filter and bulk caps", 1, 16)
    usd("Fabrication", "100 x 100 mm 4-layer insert, 5 boards, use 1", 1, 16, "https://jlcpcb.com/")
    usd("Fabrication", "80 x 80 mm 4-layer tile, 5 boards, use 4", 1, 14, "https://jlcpcb.com/")
    add(
        "Assembly",
        "Cuttable headers and wire terminations",
        1,
        18,
        match=lambda k, v: v["ref"].startswith("J"),
    )
    assert not refs, refs
    add("Assembly", "Shielded pairs, ribbon, sockets, wire, VBUS-blocked service lead", 1, 34)
    add("Assembly", "Paste, solder, flux, wick, cleaning and heatshrink", 1, 28)
    usd("Delivery", "Combined international and domestic delivery", 1, 55)
    usd("Reserve", "Order minima, fees, small spares", 1, 40)
    return rows


def evaluate(rows):
    groups = defaultdict(D)
    priced = usd = allowance = D(0)
    for r in rows:
        n = r["nzd_incl_gst"]
        groups[r["group"]] += n
        if r["basis"] == "list":
            priced += n
        if r["currency"] == "USD":
            usd += n
        if r["basis"] == "allowance":
            allowance += n
    total = sum(groups.values())
    return dict(
        currency="NZD",
        one_complete_DIY_unit=True,
        gst_percent=15,
        nzd_per_usd=float(FX),
        costs={k: float(v) for k, v in groups.items()},
        total=float(total),
        space_below_900=float(900 - total),
        remaining_after_parts_excluding_freight_and_reserve=float(
            900 - total + groups["Delivery"] + groups["Reserve"]
        ),
        current_lists_only=float(priced),
        project_prices=float(total - allowance - priced),
        allowances=float(allowance),
        fx_10pct_worse=float(cents(total + usd / 10)),
        allowances_10pct_higher=float(cents(total + allowance / 10)),
        with_C06_hardware_budget=float(total - groups["Assembly"] + D("192.19")),
        saved_vs_C06=float(D("1571.70") - total),
        quoted=False,
    )


if __name__ == "__main__":
    rows = lots()
    with (ROOT / "orders.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    result = json.dumps(evaluate(rows), indent=2) + "\n"
    (ROOT / "cost-check.json").write_text(result)
    print(result)
