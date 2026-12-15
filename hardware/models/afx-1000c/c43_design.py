"""C43 passive input ladder. Reuse the C42 line driver and relay control."""

import shutil
import subprocess

import c42_design

from hardware.electronics.common.flat_schematic import generate

BASE = c42_design.BASE
ROOT = BASE / "c43"
AUDIO = ROOT / "audio"
DROP = {"C400", "U28", "C410", "C411", "C412", "C430", "C431", "C432", "D410", "D411", "D412", "D413"}
LADDER = {
    0: ("11.3k", "C861088", "IN", "HI"),
    1: ("3.01k", "C705772", "HI", "LO"),
    2: ("3.01k", "C705772", "LO", "GND"),
    9: ("1.5k", "C335081", "LO", "NC"),
}


def contract():
    parts = [p for p in c42_design.contract() if p["ref"] not in DROP]
    d = {p["ref"]: p for p in parts}
    for p in parts:
        if p["source"] == "See c42/orders.csv":
            p["source"] = "See c43/orders.csv"
    d["R74"]["note"] = "Hold cable low even before Seed input setup."
    d["K1"]["note"] = "H1 winding only. C43 with C40 S2."
    for offset, side in [(410, "L"), (430, "R")]:
        for i, (v, sku, a, b) in LADDER.items():
            r = d[f"R{offset + i}"]
            r.update(
                part=v + " 0.1%",
                source=f"https://www.lcsc.com/product-detail/{sku}.html",
                note="Passive ladder. Use C43 firmware only.",
            )
            for pin, n in zip(r["pins"], (a, b), strict=True):
                pin["net"] = n if n == "GND" else f"{n}_{side}"
    for pin, n in zip(d["K2"]["pins"][1:7], ["NC_L", "ADC_L", "HI_L", "HI_R", "ADC_R", "NC_R"], strict=True):
        pin["net"] = n
        pin["kind"] = "passive"
    return parts


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    old = c42_design.AUDIO
    shutil.copy(old / "insert.kicad_pro", AUDIO)
    shutil.copytree(old / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C43A",
        "insert",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C43 / PASSIVE INPUT / ENGINEERING HOLD"),
            (20.32, 25.4, "C40 S2 POWER / C21 PANEL / C43 FIRMWARE ONLY / H1 BYPASS"),
            (20.32, 32.0, "K2 K3 IM21GR / MAIN NC / SEND NO / CHECK BOTH POLES"),
            (165.1, 1651.0, "Q2 LOW SIDE / SEPARATE BALLASTS / D2 COMMON CLAMP"),
            (723.9, 1574.8, "U39 / LTAEN / PIN 1 IN / STAT OPEN / CTL LOW"),
        ],
        page=(1020, 1820),
        flags=[
            (v, 76.2 + 127 * i, 1752.6) for i, v in enumerate(["GND", "FUSED5", "+3V3", "A24", "TIMER_VDD"])
        ],
    )
    f = AUDIO / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    subprocess.run(["/usr/bin/python3", BASE / "c43_route.py"], cwd=BASE, check=True)


if __name__ == "__main__":
    build()
