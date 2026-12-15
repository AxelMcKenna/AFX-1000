"""C34 keeps the C33 supply. Take D28 from a second buffer on the stereo board."""

import json
import shutil
from copy import deepcopy
from pathlib import Path

from hardware.electronics.common.flat_schematic import generate

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c34"
AUDIO = ROOT / "audio"
MASTER = BASE / "c32/audio"
BEFORE = BASE / "c33"
NEW = {"U38", "C36", "R73", "R74"}


def contract():
    parts = json.loads((MASTER / "components.json").read_text())
    d = {p["ref"]: p for p in parts}
    d["J_BP2"]["pins"][2]["net"] = "D28"
    for ref, old, x, nets, note in [
        (
            "U38",
            "U35",
            215.9,
            [None, "RELAY_PERMISSION", "GND", "D28_DRIVE", "+3V3"],
            "Feedback buffer only. TI DBV. Leave pad 1 open. Pin 4 must not connect to U35 pin 4.",
        ),
        ("C36", "C22", 355.6, ["+3V3", "GND"], "Local U38 bypass. Same loose lot as A.C22."),
        (
            "R73",
            "R55",
            495.3,
            ["D28_DRIVE", "D28"],
            "Limit cable fault current. Do not bridge. Same lot as R55.",
        ),
        (
            "R74",
            "R410",
            635.0,
            ["D28", "GND"],
            "Hold cable low even before Seed input setup. Same lot as R410.",
        ),
    ]:
        item = deepcopy(d[old])
        item.update(ref=ref, x=x, y=1600.2, note=note)
        if ref == "U38":
            item.update(part="SN74AUP1G17DBVR", source="https://www.ti.com/lit/ds/symlink/sn74aup1g17.pdf")
        else:
            item["source"] = "See c34/orders.csv"
        for pin, net in zip(item["pins"], nets, strict=True):
            pin["net"] = net
        parts.append(item)
    return parts


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    shutil.copy(MASTER / "insert.kicad_pro", AUDIO)
    shutil.copytree(MASTER / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C34A",
        "insert",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C34 / INSERT WITH C33 POWER AND C21 PANEL / REVIEW ONLY"),
            (20.32, 25.4, "C33 FIRMWARE / U35 TO Q1 / U38 TO R73 AND D28 / DO NOT JOIN OUTPUTS"),
        ],
        page=(1020, 1750),
        flags=[(v, 76.2 + 127 * i, 1676.4) for i, v in enumerate(["GND", "+5V", "+3V3", "A24", "TIMER_VDD"])],
    )
    f = AUDIO / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))


if __name__ == "__main__":
    build()
