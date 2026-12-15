"""C46 stereo insert. Reuse the reference supervisor to detect loss of FUSED5."""

import shutil
import subprocess
from copy import deepcopy

import c44_design

from hardware.electronics.common.flat_schematic import generate

BASE = c44_design.BASE
ROOT = BASE / "c46"
AUDIO = ROOT / "audio"
DROP = {"C502", "C503"}
CHANGES = {
    "R60": ("R57", "C667000", "FUSED5", "ENTRY_SENSE", "Upper arm at U39 input. Check 4.99k."),
    "R501": ("R58", "C705772", "ENTRY_SENSE", "GND", "Lower arm at U32. Check 3.01k."),
    "R500": ("R600", "C861303", "+5V", "GND", "Local bleed. Same 2.67k lot as R600."),
    "R542": ("R55", "C335081", "FUSED5", "GND", "Entry bleed. Same 1.5k lot as R55."),
}


def contract():
    parts = c44_design.contract()
    d = {p["ref"]: p for p in parts}
    for p in parts:
        if p["source"] == "See c44/orders.csv":
            p["source"] = "See c46/orders.csv"
        for pin in p["pins"]:
            if pin["net"] == "REF_SENSE":
                pin["net"] = "ENTRY_SENSE"
    d["U32"]["note"] = "AVR marking. G18 only. Monitors FUSED5 ahead of U39."
    d["K1"]["note"] = "H1 winding only. C46 with C45 S2."
    extra = deepcopy(d["R55"])
    extra.update(ref="R542", x=d["C502"]["x"], y=d["C502"]["y"])
    parts.append(extra)
    d["R542"] = extra
    for ref, (donor, code, a, b, note) in CHANGES.items():
        p = d[ref]
        assert p["footprint"] == d[donor]["footprint"]
        p.update(
            part=d[donor]["part"], source="https://www.lcsc.com/product-detail/" + code + ".html", note=note
        )
        p["pins"][0]["net"] = a
        p["pins"][1]["net"] = b
    return [p for p in parts if p["ref"] not in DROP]


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    old = c44_design.AUDIO
    shutil.copy(old / "insert.kicad_pro", AUDIO)
    shutil.copytree(old / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C46A",
        "insert",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C46 / DUAL SUPPLY MONITOR / ENGINEERING HOLD"),
            (20.32, 25.4, "C45 S2 POWER / C21 PANEL / C44 FIRMWARE ONLY / H1 BYPASS"),
            (20.32, 32.0, "K3 IM21GR ONLY / MAIN NC / SEND NO / CHECK BOTH POLES"),
            (20.32, 38.1, "U32 SENSES FUSED5 / U26 SENSES +5V / ENTRY AND LOCAL BLEEDS REQUIRED"),
            (165.1, 1651.0, "Q2 LOW SIDE / R541 ONLY / D2 CLAMP"),
            (723.9, 1574.8, "U39 / LTAEN / PIN 1 IN / STAT OPEN / CTL LOW"),
        ],
        page=(1020, 2090),
        flags=[
            (v, 76.2 + 127 * i, 2032.0) for i, v in enumerate(["GND", "FUSED5", "+3V3", "A24", "TIMER_VDD"])
        ],
    )
    f = AUDIO / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    subprocess.run(["/usr/bin/python3", BASE / "c46_route.py"], cwd=BASE, check=True)


if __name__ == "__main__":
    build()
