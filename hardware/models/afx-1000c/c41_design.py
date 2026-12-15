"""C41. Limit the stored reference current into U28 pins 3 and 5."""

import shutil
import subprocess
from copy import deepcopy

import c39_design

from hardware.electronics.common.flat_schematic import generate

BASE = c39_design.BASE
ROOT = BASE / "c41"
AUDIO = ROOT / "audio"
SKU = "C23179"
MPN = "0603WAF4700T5E"
URL = "https://www.lcsc.com/product-detail/" + SKU + ".html"


def contract():
    parts = c39_design.contract()
    for p in parts:
        if p.get("source") == "See c39/orders.csv":
            p["source"] = "See c41/orders.csv"
    d = {p["ref"]: p for p in parts}
    d["K1"]["note"] = "H1 winding only. C41 evaluation with C40 S2 supply."
    r = deepcopy(d["R412"])
    r.update(
        ref="R542",
        part="470 1%",
        x=495.3,
        y=1676.4,
        source=URL,
        note="470 ohm only. Limits C502 current into U28.3/.5. Never bridge.",
    )
    r["pins"][0]["net"] = "VREF_2V5"
    r["pins"][1]["net"] = "BIAS_IN"
    parts.append(r)
    for i in (2, 4):
        pin = d["U28"]["pins"][i]
        assert pin["number"] == str(i + 1) and pin["net"] == "VREF_2V5"
        pin["net"] = "BIAS_IN"
    return parts


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    old = c39_design.AUDIO
    shutil.copy(old / "insert.kicad_pro", AUDIO)
    shutil.copytree(old / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C41A",
        "insert",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C41 / REFERENCE INPUT PROTECTION STUDY / ENGINEERING HOLD"),
            (20.32, 25.4, "C40 S2 POWER / C21 PANEL / C33 FIRMWARE / H1 BYPASS ONLY"),
            (20.32, 32.0, "K2 AND K3 = IM21GR 3 V / 82 OHM EACH / DO NOT FIT G6K"),
            (165.1, 1651.0, "Q2 LOW SIDE / SEPARATE BALLASTS / D2 COMMON CLAMP"),
            (444.5, 1651.0, "R542 / 470 OHM / C502 TO U28 PINS 3 AND 5"),
            (723.9, 1574.8, "U39 / LTAEN / PIN 1 IN / STAT OPEN / CTL LOW"),
        ],
        page=(1020, 1820),
        flags=[
            (v, 76.2 + 127 * i, 1752.6) for i, v in enumerate(["GND", "FUSED5", "+3V3", "A24", "TIMER_VDD"])
        ],
    )
    f = AUDIO / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    subprocess.run(["/usr/bin/python3", BASE / "c41_route.py"], check=True, cwd=BASE)


if __name__ == "__main__":
    build()
