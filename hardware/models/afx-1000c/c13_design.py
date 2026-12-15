"""C13 changes only the insert. C12 panel, firmware, case and power board stay paired."""

import csv
import json
from pathlib import Path

from c12_costs import lots as old_lots
from c12_costs import summary
from c12_design import contract

from hardware.electronics.common.flat_schematic import generate

ROOT = Path(__file__).resolve().parent / "c13"
PREVIOUS = ROOT.parent / "c12"
AUDIO = ROOT / "audio"
SOURCE = "https://www.st.com/resource/en/datasheet/stps2l40.pdf"


def audio():
    parts = contract("insert")
    for p in parts:
        if p["ref"] == "K1":
            p["footprint"] = "RMX_C13:G5V-2_1mm"
        if p["ref"] == "D24":
            assert [(s["name"], s["net"]) for s in p["pins"]] == [("K", "A24"), ("A", "VIN24")]
            p.update(
                part="STPS2L40AF",
                footprint="RMX_C13:STPS2L40AF",
                source=SOURCE,
                note="F2L4. SMA Flat. Band faces A24, pad 1. Qualify loaded drop, reverse transients and leakage.",
            )
    return parts


def lots():
    rows = old_lots()
    (row,) = [r for r in rows if "A.D24" in r["placements"].split()]
    assert row["basis"] == "allowance" and row["nzd_incl_gst"] == 9
    row.update(order="F1, TVS, FETs, D24 STPS2L40AF and other Schottkys")
    return rows


if __name__ == "__main__":
    generate(
        AUDIO,
        "C13A",
        "insert",
        audio(),
        [
            (25.4, 17.78, "AFX-1000C C13 / INSERT / USE WITH C12 POWER AND PANEL / REVIEW ONLY"),
            (25.4, 25.4, "D24 STPS2L40AF / BAND TO A24 / TEST UNDER LOAD BEFORE AUDIO"),
        ],
        page=(1020, 1570),
        flags=[(v, 76.2 + 127 * i, 1524) for i, v in enumerate(["GND", "+5V", "+3V3", "A24"])],
    )
    for f in (AUDIO / "fp-lib-table", AUDIO / "bom.csv"):
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    rows = lots()
    with (ROOT / "orders.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (ROOT / "cost-check.json").write_text(json.dumps(summary(), indent=2) + "\n")
