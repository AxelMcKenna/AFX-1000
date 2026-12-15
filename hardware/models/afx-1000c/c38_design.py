"""Generate the C38 ideal-diode evaluation insert, leaving C37 intact."""

import shutil
import subprocess
from copy import deepcopy

import c37_design

from hardware.electronics.common.flat_schematic import generate

BASE = c37_design.BASE
ROOT = BASE / "c38"
AUDIO = ROOT / "audio"


def contract():
    parts = c37_design.stereo()
    for p in parts:
        if p.get("source") == "See c37/orders.csv":
            p["source"] = "See c38/orders.csv"
    d = {p["ref"]: p for p in parts}
    assert d["F1"]["pins"][1]["net"] == "+5V"
    d["F1"]["pins"][1]["net"] = "FUSED5"
    d["K1"]["note"] = "H1 winding only. C38 insert evaluation with C37D S2 supply."
    ic = deepcopy(d["U35"])
    ic.update(
        ref="U39",
        part="LTC4411ES5#TRPBF",
        x=774.7,
        y=1600.2,
        source="https://www.analog.com/media/en/technical-documentation/data-sheets/4411fa.pdf",
        note="S5 ThinSOT. CTL grounded. STAT unconnected. Verify reverse pulse and forward drop.",
    )
    for pin, (name, kind, net) in zip(
        ic["pins"],
        [
            ("IN", "power_in", "FUSED5"),
            ("GND", "power_in", "GND"),
            ("CTL", "input", "GND"),
            ("STAT", "open_collector", None),
            ("OUT", "power_out", "+5V"),
        ],
        strict=True,
    ):
        pin.update(name=name, kind=kind, net=net)
    cap = deepcopy(d["C501"])
    cap.update(
        ref="C504",
        part="4.7uF X7R 35V",
        x=914.4,
        y=1600.2,
        source="https://www.lcsc.com/product-detail/C76651.html",
        note="C2012X7R1V475KT000E. Share W.C2 lot. Screen biased value and total charging load.",
    )
    cap["pins"][0]["net"] = "FUSED5"
    return [*parts, ic, cap]


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    old = c37_design.AUDIO
    shutil.copy(old / "insert.kicad_pro", AUDIO)
    shutil.copytree(old / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C38A",
        "insert",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C38 / REVERSE CURRENT EVALUATION ONLY / ENGINEERING HOLD"),
            (20.32, 25.4, "C37D S2 POWER / C21 PANEL / C33 FIRMWARE / H1 RELAY ONLY"),
            (20.32, 32.0, "J_PWR1 > F1 > FUSED5 > U39 > +5V / C504 AT IN / C500 AND C501 AT OUT"),
            (723.9, 1574.8, "U39 / LTAEN / PIN 1 IN / STAT OPEN / CTL LOW"),
        ],
        page=(1020, 1750),
        flags=[
            (v, 76.2 + 127 * i, 1676.4) for i, v in enumerate(["GND", "FUSED5", "+3V3", "A24", "TIMER_VDD"])
        ],
    )
    f = AUDIO / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    f = AUDIO / "bom.csv"
    f.write_text(f.read_text())
    subprocess.run(["/usr/bin/python3", BASE / "c38_route.py"], check=True, cwd=BASE)


if __name__ == "__main__":
    build()
