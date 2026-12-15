"""Second, filtered current limit for the J3 feed. No new harness connections."""

import shutil
from pathlib import Path

import c33_design

from hardware.electronics.common.flat_schematic import generate

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c35"
POWER = ROOT / "power"
OLD = c33_design.POWER


def contract():
    parts = c33_design.contract()
    p = {r["ref"]: r for r in parts}
    p["U15"]["pins"][5]["net"] = p["C35"]["pins"][0]["net"] = "LIMITED5"

    def add(ref, base, x, y, nets, note, value=None, names=None, url=""):
        part = dict(p[base], ref=ref, x=x, y=y, note=note, source=url, part=value or p[base]["part"])
        part["pins"] = [dict(pin, net=n) for pin, n in zip(part["pins"], nets.split(), strict=True)]
        if names:
            for pin, name in zip(part["pins"], names.split(), strict=True):
                pin["name"] = name
        parts.append(part)

    add(
        "R39",
        "R12",
        88.9,
        1369.06,
        "LIMITED5 INSERT5",
        "Vishay WSL0805R0390DEA candidate. Screen assembled transfer resistance including pad and drift.",
        "0.039R 0.5%",
        url="https://www.vishay.com/docs/30100/wsl.pdf",
    )
    parts[-1]["footprint"] = "RMX_C12:WSL0805_39m"
    add(
        "U16",
        "U13",
        215.9,
        1369.06,
        "GND GND PROTECTED LIMITED5 INSERT5 I_MON",
        "DCK gain 200. Kelvin pickup. REF grounded. Check marking 1DS.",
        "INA190A4IDCKR",
        "REF GND VS IN+ IN- OUT",
        "https://www.ti.com/lit/ds/symlink/ina190.pdf",
    )
    add("C36", "C35", 342.9, 1369.06, "PROTECTED GND", "Local bypass U16.")
    parts[-1]["footprint"] = "Capacitor_SMD:C_0603_1608Metric"
    add("R40", "R24", 469.9, 1369.06, "I_MON I_AVG", "Filter time constant with C38. Check total leakage.")
    add(
        "R41", "R24", 88.9, 1463.04, "REF25 I_TRIP", "Reference upper. Same loose lot as W.R18.", "2.43k 0.1%"
    )
    add("R42", "R24", 215.9, 1463.04, "I_TRIP GND", "Reference lower, 1.5% including drift.")
    add(
        "U17",
        "U11",
        342.9,
        1463.04,
        "BAD_N GND I_TRIP I_AVG PROTECTED",
        "Open drain only. Verify shared preset at U8.4.",
        "TLV9021DCKR",
        "OUT V- IN+ IN- V+",
        "https://www.ti.com/lit/ds/symlink/tlv9021.pdf",
    )
    add("C37", "C35", 469.9, 1463.04, "PROTECTED GND", "Local bypass U17.")
    add("C38", "C35", 88.9, 1557.02, "I_AVG GND", "Filter. Verify 80-120 nF effective at bias.")
    return parts


def build():
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(OLD / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(OLD / "power.kicad_pro", POWER)
    # Vishay 30100, WSL0805 in the 10 to 200 milliohm range.
    (
        POWER / "RMX_C12.pretty/WSL0805_39m.kicad_mod"
    ).write_text("""(footprint "WSL0805_39m" (version 20241229) (generator "pcbnew")
 (layer "F.Cu") (attr smd)
 (descr "Vishay WSL0805, 10 to 200 mOhm, 30100 page 2")
 (property "Reference" "REF**" (at 0 -2 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
 (property "Value" "WSL0805_39m" (at 0 2 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
 (fp_rect (start -1.9 -1.22) (end 1.9 1.22) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))
 (fp_rect (start -1.015 -0.635) (end 1.015 0.635) (stroke (width 0.1) (type default)) (fill none) (layer "F.Fab"))
 (pad "1" smd rect (at -1.015 0) (size 1.27 1.93) (layers "F.Cu" "F.Paste" "F.Mask"))
 (pad "2" smd rect (at  1.015 0) (size 1.27 1.93) (layers "F.Cu" "F.Paste" "F.Mask"))
)
""")
    generate(
        POWER,
        "C35W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C35 POWER / ENGINEERING HOLD / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 PIN 6 VIA R30 / FORCED PWM / R15 1.30k"),
            (20.32, 675.64, "U5 CODE 6 / U6 CLEAR_N = !ARMED OR FAULT_N / U7 ADJUSTABLE RESET"),
            (20.32, 789.94, "REG5 WINDOW / READY FALL TRIP / U15 LATCH / UV ON INSERT5 / UNPLUG TO ISOLATE"),
            (20.32, 1318.26, "SUSTAINED CURRENT / U15 > R39 > J3 / U16 > FILTER > U17 > BAD_N > U8.4"),
        ],
        page=(550, 1626),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))


if __name__ == "__main__":
    build()
