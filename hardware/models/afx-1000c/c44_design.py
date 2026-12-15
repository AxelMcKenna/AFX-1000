"""C44. Fixed fault-tolerant attenuators and one output range relay."""

import shutil
import subprocess
from copy import deepcopy

import c43_design

from hardware.electronics.common.flat_schematic import generate

BASE = c43_design.BASE
ROOT = BASE / "c44"
AUDIO = ROOT / "audio"
DROP = {"K2", "R540"} | {f"R{n + i}" for n in (410, 430) for i in (0, 1, 2, 3, 9)}
BANKS = {"L": 600, "R": 610}
SERIES = "C861303"
RETURN = "C861088"


def contract():
    old = c43_design.contract()
    parts = [p for p in old if p["ref"] not in DROP]
    d = {p["ref"]: p for p in parts}
    for p in parts:
        if p["source"] == "See c43/orders.csv":
            p["source"] = "See c44/orders.csv"
    d["K1"]["note"] = "H1 winding only. C44 with C40 S2."
    d["K3"]["note"] = "IM21GR 3 V monostable. Pin 1 positive. R541 is the only ballast."
    for col, (side, first) in enumerate(BANKS.items()):
        for i in range(10):
            upper = i < 5
            code = SERIES if upper else RETURN
            comp = deepcopy(d["R60"])
            comp.update(
                ref=f"R{first + i}",
                part="2.67k 0.1%" if upper else "11.3k 0.1%",
                x=76.2 + 139.7 * (i % 5),
                y=1752.6 + col * 127 + (i // 5) * 63.5,
                source=f"https://www.lcsc.com/product-detail/{code}.html",
                note="Series. Never bridge." if upper else "Independent return. All five required.",
            )
            nodes = ["IN"] + [f"ATT{j}" for j in range(1, 5)] + ["ADC"]
            a, b = (nodes[i], nodes[i + 1]) if upper else ("ADC", "GND")
            comp["pins"][0]["net"] = a + "_" + side
            comp["pins"][1]["net"] = b + "_" + side if upper else "GND"
            parts.append(comp)
    assert len(parts) == 140
    return parts


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    old = c43_design.AUDIO
    shutil.copy(old / "insert.kicad_pro", AUDIO)
    shutil.copytree(old / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C44A",
        "insert",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C44 / FIXED INPUT / ENGINEERING HOLD"),
            (20.32, 25.4, "C40 S2 POWER / C21 PANEL / C44 FIRMWARE ONLY / H1 BYPASS"),
            (20.32, 32.0, "K3 IM21GR ONLY / MAIN NC / SEND NO / CHECK BOTH POLES"),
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
    subprocess.run(["/usr/bin/python3", BASE / "c44_route.py"], cwd=BASE, check=True)


if __name__ == "__main__":
    build()
