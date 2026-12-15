"""Add the C36 monitor to the C34 one-unit purchase. GST and minimum buys included."""

import shutil

import c33_build
from c22_build import FX, TAX, D, cents, rows, write
from c36_design import BASE, ROOT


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
    return c33_build.generate(save, root=ROOT, buffered=True, monitor=monitor, power_revision="C36")


if __name__ == "__main__":
    print(generate(True))
