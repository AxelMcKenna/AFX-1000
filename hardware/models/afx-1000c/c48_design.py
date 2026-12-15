"""Generate the C48B controller with the display reservoir mounted at J4."""

import json
import shutil
import subprocess
from copy import deepcopy
from pathlib import Path

from hardware.electronics.common.flat_schematic import generate

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c48"
OLD = BASE / "c21/controller"
PANEL = ROOT / "controller"
PART = "16ZLH470MEFC8X11.5"
FOOTPRINT = "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"


KEY = "KH_6x6_5_9mm"
DRAWING = "https://datasheet.lcsc.com/datasheet/pdf/bfb177cd029a53c4037704a4b28b8972.pdf"


def contract():
    items = json.loads((OLD / "components.json").read_text())
    keys = [r for r in items if r["part"] == "KH-6X6X5H-STM"]
    assert len(keys) == 29
    for switch in keys:
        assert switch["footprint"] == "RMX_C12:KH_6x6_5"
        switch.update(footprint="RMX_C12:" + KEY, source=DRAWING)
    c = deepcopy(next(x for x in items if x["ref"] == "C1"))
    c.update(
        ref="C26",
        part=PART,
        footprint=FOOTPRINT,
        source="https://www.lcsc.com/product-detail/C109066.html",
        note="470 uF 16 V. Fit on back after SMT. Pad 1 positive to J4.3, pad 2 striped negative to J4.4. No harness capacitor.",
        x=203.2,
        y=2133.6,
    )
    assert [p["net"] for p in c["pins"]] == ["+5V", "GND"]
    c["pins"][0]["name"] = "+"
    c["pins"][1]["name"] = "-"
    return items + [c]


def build(dest):
    dest.mkdir(exist_ok=True, parents=True)
    for name in ("assembly-bom.csv", "positions.csv", "panel.kicad_pro"):
        shutil.copyfile(OLD / name, dest / name)
    library = "RMX_C12.pretty"
    old = "KH_6x6_5"
    shutil.copytree(
        OLD / library, dest / library, dirs_exist_ok=True, ignore=shutil.ignore_patterns(old + ".kicad_mod")
    )
    # The 8 mm dimension is the gap between inner edges. Land centres are 9 mm apart.
    fp = (OLD / library / (old + ".kicad_mod")).read_text()
    assert fp.count("(size 2 1)") == 4
    fp = fp.replace(old, KEY).replace("(size 2 1)", "(size 1 1)")
    for x in ("4", "-4"):
        assert fp.count("(at " + x + " ") == 2
        fp = fp.replace("(at " + x + " ", "(at " + x + ".5 ")
    (dest / library / (KEY + ".kicad_mod")).write_text(fp)
    bom = dest / "assembly-bom.csv"
    assert bom.read_bytes().count(old.encode()) == 1
    bom.write_bytes(bom.read_bytes().replace(old.encode(), KEY.encode()))
    # Preserve existing symbol and sheet IDs so that PCB paths continue to match.
    generate(
        dest,
        "C12P",
        "panel",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C48B / PANEL / A1, JST AND C26 ON BACK / REVIEW ONLY"),
            (
                304.8,
                2133.6,
                "C26 / 470 uF 16 V / 1 POSITIVE TO J4.3 / 2 STRIPED NEGATIVE TO J4.4 / NO INLINE CAPACITOR",
            ),
        ],
        page=(1550, 2220),
        flags=[(v, 76.2 + i * 152.4, 2184.4) for i, v in enumerate(["GND", "+3V3", "+5V"])],
    )
    for name in ("fp-lib-table", "panel.kicad_sch", "bom.csv"):
        p = dest / name
        p.write_text(p.read_text().replace("KICAD10_", "KICAD9_").replace('(rev "C12P")', '(rev "C48B")'))
    subprocess.run(["/usr/bin/python3", BASE / "c48_route.py", dest], check=True, cwd=BASE)


if __name__ == "__main__":
    build(PANEL)
