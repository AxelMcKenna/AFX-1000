"""Add the C36 monitor to the C34 one-unit purchase. GST and minimum buys included."""

import shutil

import c33_build
from c22_build import FX, TAX, D, cents, rows, write
from c36_design import BASE, ROOT


def reservoirs():
    # Distributor USD at the first break, with full minimum purchases.
    # The cable capacitor has no PCB placement. P.J4 itself remains a separate header.
    for sku, model, maker, size, pitch, uf, volts, qty, stock, price, ref in [
        ("C442859", "LKMB0901V470MF", "Ymin", "D5xL9", "2", 47, 35, 10, 960, "0.0753", "W.C7"),
        ("C88723", "50PX220MEFC10X12.5", "Rubycon", "D10xL12.5", "5", 220, 50, 5, 13300, "0.1219", "W.C8"),
        ("C109066", "16ZLH470MEFC8X11.5", "Rubycon", "D8xL11.5", "3.5", 470, 16, 5, 75850, "0.1201", ""),
    ]:
        yield dict(
            sku=sku,
            model=model,
            maker=maker,
            package=f"Through Hole,{size}mm",
            description=f"CAP ALUM {uf}uF ±20% {volts}V TH",
            value=f"{uf}uF",
            tolerance="±20%",
            tempco="",
            voltage=f"{volts}V",
            pitch=pitch + "mm",
            power="",
            minimum_qty=str(qty),
            stock_seen=str(stock),
            buy_qty=str(qty),
            usd_unit=price,
            placements=ref,
            url=c33_build.LCSC + sku + ".html",
        )


def generate(save=False):
    parent = BASE / "c34"
    lots = rows(parent / "sourcing.csv")
    additions = {
        "C30926": "W.C36",
        "C49678": "W.C37 W.C38",
        "C22788": "W.R40",
        "C705772": "W.R41",
        "C309083": "W.R42",
    }
    for lot in lots:
        if lot["sku"] in additions:
            lot["placements"] += " " + additions[lot["sku"]]
    lots.extend(reservoirs())
    if save:
        write(ROOT / "sourcing.csv", lots)
        for source in [parent / "quote.py", BASE / "c33/tones.py"]:
            shutil.copy(source, ROOT)
    assert lots == rows(ROOT / "sourcing.csv")
    assert (ROOT / "quote.py").read_bytes() == (parent / "quote.py").read_bytes()
    assert (ROOT / "tones.py").read_bytes() == (BASE / "c33/tones.py").read_bytes()
    parts = {r["Reference"]: r["Part_or_value"] for r in rows(ROOT / "power/bom.csv")}
    monitor = []
    for ref, item, qty, price, product in [
        ("U16", "INA190A4IDCKR", 1, "1.002", "INA190"),
        ("U17", "TLV9021DCKR", 1, "0.618", "TLV9021"),
        ("R39", "WSL0805R0390FEA", 10, "0.50", ""),
    ]:
        assert parts[ref] == (item if product else "0.039R 1%")
        monitor.append(
            dict(
                group="Power",
                order=item,
                paid_qty=qty,
                currency="USD",
                unit=price,
                basis="list" if product else "allowance",
                nzd_incl_gst=cents(FX * TAX * qty * D(price)),
                source=f"https://www.ti.com/product/{product}/part-details/{item}"
                if product
                else "https://www.vishay.com/docs/30100/wsl.pdf",
                placements="W." + ref,
            )
        )
    return c33_build.generate(
        save, root=ROOT, buffered=True, monitor=monitor, power_revision="C36", inline_sku="C109066"
    )


if __name__ == "__main__":
    print(generate(True))
