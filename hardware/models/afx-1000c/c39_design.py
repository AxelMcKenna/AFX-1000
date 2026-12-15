"""Build the C39 lower-current gain relay insert from C38. KiCad 9."""

import shutil
import subprocess
from copy import deepcopy

import c38_design

from hardware.electronics.common.flat_schematic import generate

BASE = c38_design.BASE
ROOT = BASE / "c39"
AUDIO = ROOT / "audio"
RELAY = "IM21GR"
BALLAST = "CRCW120682R0FKEAHP"
TE = "https://nz.element14.com/te-connectivity-axicom/im21gr/signal-relay-dpdt-2a-250vac-smd/dp/2748121"
VISHAY = "https://nz.element14.com/vishay/crcw120682r0fkeahp/res-82r-1-0-75w-1206-thick-film/dp/1738997"


def contract():
    parts = c38_design.contract()
    for p in parts:
        if p.get("source") == "See c38/orders.csv":
            p["source"] = "See c39/orders.csv"
    d = {p["ref"]: p for p in parts}
    d["K1"]["note"] = "H1 winding only. C39 evaluation with C37D S2 supply."
    for i in range(2):
        ref = f"K{i + 2}"
        k = d[ref]
        n = ref + "_RETURN"
        k.update(
            part=RELAY,
            footprint="Relay_SMD:Relay_2P2T_10x6mm_TE_IMxxG",
            source=TE,
            note="2-1462039-6. Monostable 3 V. Pin 1 positive. Only use with individual 82 ohm ballast.",
        )
        assert k["pins"][7]["net"] == "GAIN_LOW"
        k["pins"][7]["net"] = n
        r = deepcopy(d["R412"])
        r.update(
            ref=f"R{540 + i}",
            part="82 1% 0.75W",
            footprint="Resistor_SMD:R_1206_3216Metric",
            source=VISHAY,
            note=f"{BALLAST} only. Dedicated to {ref}. Verify heat under winding fault.",
            x=215.9 + i * 139.7,
            y=1676.4,
        )
        r["pins"][0]["net"] = n
        r["pins"][1]["net"] = "GAIN_LOW"
        parts.append(r)
    return parts


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    old = c38_design.AUDIO
    shutil.copy(old / "insert.kicad_pro", AUDIO)
    shutil.copytree(old / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C39A",
        "insert",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C39 / GAIN RELAY EVALUATION ONLY / ENGINEERING HOLD"),
            (20.32, 25.4, "C37D S2 POWER / C21 PANEL / C33 FIRMWARE / H1 BYPASS ONLY"),
            (20.32, 32.0, "K2 AND K3 = IM21GR 3 V / 82 OHM EACH / DO NOT FIT G6K"),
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
    f = AUDIO / "bom.csv"
    f.write_text(f.read_text())
    subprocess.run(["/usr/bin/python3", BASE / "c39_route.py"], check=True, cwd=BASE)


if __name__ == "__main__":
    build()
