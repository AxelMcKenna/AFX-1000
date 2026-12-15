"""C42. Overvoltage-tolerant U28 and increased codec isolation on C39 copper."""

import shutil
import subprocess

import c39_design
import c41_design

from hardware.electronics.common.flat_schematic import generate

BASE = c41_design.BASE
ROOT = BASE / "c42"
AUDIO = ROOT / "audio"
MPN = "ADA4099-2BRZ"
SKU = "584-" + MPN
SHEET = "https://www.analog.com/media/en/technical-documentation/data-sheets/ada4099-1_ada4099-2.pdf"
URL = "https://nz.mouser.com/en/ProductDetail/Analog-Devices/ADA4099-2BRZ?qs=sGAEpiMZZMutXGli8Ay4kDJdwYep%2Fv4xL7uU17%2F7Cbk%3D"
CHANGES = {"U28", "R412", "R432"}


def contract():
    parts = c39_design.contract()
    for p in parts:
        if p.get("source") == "See c39/orders.csv":
            p["source"] = "See c42/orders.csv"
    d = {p["ref"]: p for p in parts}
    d["K1"]["note"] = "H1 winding only. C42 evaluation with C40 S2 supply."
    d["U28"].update(
        part=MPN,
        source=SHEET,
        note="SOIC_N R-8 only. Confirm Fig. 5 and both feedback paths. Pin 5 positive, pin 6 negative. Check output injection.",
    )
    for ref in ("R412", "R432"):
        d[ref].update(
            part="470 1%", source=c41_design.URL, note="470 ohm to Seed ADC. Keep R417 and R437 at 100 ohm."
        )
    return parts


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    old = c39_design.AUDIO
    shutil.copy(old / "insert.kicad_pro", AUDIO)
    shutil.copytree(old / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C42A",
        "insert",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C42 / U28 = ADA4099-2BRZ / ENGINEERING HOLD"),
            (20.32, 25.4, "C40 S2 POWER / C21 PANEL / C33 FIRMWARE / H1 BYPASS ONLY"),
            (20.32, 32.0, "K2 AND K3 = IM21GR 3 V / 82 OHM EACH / DO NOT FIT G6K"),
            (20.32, 39.37, "ADC R412 AND R432 = 470 OHM / LINE OUT R417 AND R437 = 100 OHM"),
            (165.1, 1651.0, "Q2 LOW SIDE / SEPARATE BALLASTS / D2 COMMON CLAMP"),
            (444.5, 1651.0, "DIRECT VREF / U28 REQUIRES ADA4099-2BRZ"),
            (723.9, 1574.8, "U39 / LTAEN / PIN 1 IN / STAT OPEN / CTL LOW"),
        ],
        page=(1020, 1820),
        flags=[
            (v, 76.2 + 127 * i, 1752.6) for i, v in enumerate(["GND", "FUSED5", "+3V3", "A24", "TIMER_VDD"])
        ],
    )
    f = AUDIO / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    subprocess.run(["/usr/bin/python3", BASE / "c42_inspect.py", "--build"], check=True, cwd=BASE)


if __name__ == "__main__":
    build()
