"""Matched C37 boards. H1 relay on A, reduced threshold and slower filter on W."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import c34_design
import c36_design

from hardware.electronics.common.flat_schematic import generate

BASE = c36_design.BASE
ROOT = BASE / "c37"
AUDIO = ROOT / "audio"
POWER = ROOT / "power"
OLD = c36_design.POWER

USB = "USB4125_GF_A_0190_HandShell"
VALUES = {
    "J1": (
        "USB4125-GF-A-0190",
        "S2. Reflow six contacts. Solder all four 1.90 mm shell stakes to ground separately. Captive 5.1 V 3 A adapter only. No PD or service data.",
    ),
    "R39": ("0.040R 1%", "Vishay WSL0805R0400FEA. Screen mounted transfer, 39.40 to 40.90 mOhm."),
    "R40": ("309k 0.1%", "C37D filter. Use A.R53 lot. Include drift and leakage."),
    "R41": ("6.19k 0.1%", "C37D upper divider. Same loose lot as A.R63."),
    "R42": ("8.45k 0.1%", "C37D lower divider. Same loose lot as A.R51."),
}


def stereo():
    parts = c34_design.contract()
    for p in parts:
        if p["ref"] == "K1":
            assert p["part"] == "G5V-2 DC5"
            p.update(part="G5V-2-H1 DC5", note="High sensitivity, 166.7 ohm coil. C37D S2 power only.")
        if p.get("source") == "See c34/orders.csv":
            p["source"] = "See c37/orders.csv"
    return parts


def insert():
    text = (c34_design.AUDIO / "insert.kicad_pcb").read_text()
    assert text.count('"G5V-2 DC5"') == text.count("C34    DUAL RANGE") == 1
    return text.replace('"G5V-2 DC5"', '"G5V-2-H1 DC5"').replace("C34    DUAL RANGE", "C37    DUAL RANGE")


def contract():
    parts = c36_design.contract()
    for p in parts:
        if p["ref"] == "J1":
            p["footprint"] = "RMX_C12:" + USB
        if p["ref"] == "R39":
            p["footprint"] = "RMX_C12:WSL0805_40m"
        if p["ref"] in VALUES:
            p["part"], p["note"] = VALUES[p["ref"]]
    return parts


def shunt(text):
    # Vishay 30100 p2, WSL0805. Preserve the 2.03 x 1.27 mm body outline.
    assert text.count("(size 1.27 1.93)") == 2
    return (
        text.replace("WSL0805_39m", "WSL0805_40m")
        .replace("10 to 200 mOhm", "5 to 200 mOhm")
        .replace("(size 1.27 1.93)", "(size 1.02 1.27)")
        .replace("(at -1.015 0)", "(at -0.76 0)")
        .replace("(at  1.015 0)", "(at 0.76 0)")
        .replace("(at 1.015 0)", "(at 0.76 0)")
    )


def refill(path):
    import pcbnew as k

    b = k.LoadBoard(path)
    b.BuildConnectivity()
    k.ZONE_FILLER(b).Fill(b.Zones())
    k.SaveBoard(path, b)


def pcb():
    text = (OLD / "power.kicad_pcb").read_text().replace('"C36 POWER"', '"C37D POWER S2"')
    for item in c36_design.contract():
        ref = item["ref"]
        if ref in VALUES:
            head, tail = text.split(f'(property "Reference" "{ref}"')
            marker = '(property "Value" "'
            prior = marker + item["part"] + '"'
            assert prior in tail.split('(property "Datasheet"')[0]
            tail = tail.replace(prior, marker + VALUES[ref][0] + '"', 1)
            text = head + f'(property "Reference" "{ref}"' + tail
    # The stock library pastes all four plated slots. S2 reflows only the
    # surface contacts and uses a separate solder operation for the stakes.
    old_usb = "USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal"
    assert text.count("Connector_USB:" + old_usb) == 1
    text = text.replace("Connector_USB:" + old_usb, "RMX_C12:" + USB)
    text = text.replace(old_usb + ".step", old_usb.replace("-x_6P", "-x-0190_6P") + ".step")
    text = text.replace("1mm stake:", "1.9mm stake, no shell paste:")
    slots = '(layers "*.Cu" "*.Mask" "F.Paste")'
    assert text.count(slots) == 4
    text = text.replace(slots, '(layers "*.Cu" "*.Mask")')
    # Bring the main feed inside pad 1. Keep the two 0.24 mm sense entry points separate.
    for old, new in [
        ("(end 44.7 39.2)", "(end 44.96 38.94)"),
        ("(start 44.7 39.2)", "(start 44.96 38.94)"),
        ("(end 44.7 41.2)", "(end 44.96 41.2)"),
        ("(start 47.015 41.2)", "(start 46.76 41.2)"),
    ]:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "power.kicad_pcb"
        shutil.copy(OLD / "power.kicad_pro", tmp)
        dest.write_text(shunt(text))
        subprocess.run(["/usr/bin/python3", __file__, "--refill", dest], check=True)
        return dest.read_text()


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    shutil.copy(c34_design.AUDIO / "insert.kicad_pro", AUDIO)
    shutil.copytree(c34_design.AUDIO / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C37A",
        "insert",
        stereo(),
        [
            (20.32, 17.78, "AFX-1000C C37 / H1 INSERT WITH C37D POWER S2 AND C21 PANEL / REVIEW ONLY"),
            (20.32, 25.4, "C33 FIRMWARE / U35 TO Q1 / U38 TO R73 AND D28 / DO NOT JOIN OUTPUTS"),
        ],
        page=(1020, 1750),
        flags=[
            (v, 76.2 + 127 * i, 1676.4) for i, v in enumerate(["GND", "+5V", "+3V3", "A24", "TIMER_VDD"])
        ],
    )
    f = AUDIO / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))

    bom = AUDIO / "bom.csv"
    bom.write_text(bom.read_text())
    (AUDIO / "insert.kicad_pcb").write_text(insert())
    POWER.mkdir(parents=True, exist_ok=True)
    lib = "RMX_C12.pretty"
    shutil.copytree(
        OLD / lib, POWER / lib, dirs_exist_ok=True, ignore=shutil.ignore_patterns("WSL0805_39m.kicad_mod")
    )
    (POWER / lib / "WSL0805_40m.kicad_mod").write_text(
        shunt((OLD / lib / "WSL0805_39m.kicad_mod").read_text())
    )
    shutil.copy(OLD / "power.kicad_pro", POWER)
    (POWER / "power.kicad_pcb").write_text(pcb())
    generate(
        POWER,
        "C37W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C37D POWER S2 / ENGINEERING HOLD / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 PIN 6 VIA R30 / FORCED PWM / R15 1.30k"),
            (20.32, 675.64, "U5 CODE 6 / U6 CLEAR_N = !ARMED OR FAULT_N / U7 ADJUSTABLE RESET"),
            (
                20.32,
                789.94,
                "REG5 WINDOW / READY FALL TRIP / U15 LATCH / UV ON INSERT5 / UNPLUG TO ISOLATE",
            ),
            (20.32, 1318.26, "H1 ONLY / U15 > R39 > J3 / U16 > FILTER > U17 > BAD_N / R40 309k / R41 6k19 / R42 8k45"),
        ],
        page=(550, 1626),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--refill"]:
        refill(sys.argv[2])
    else:
        build()
