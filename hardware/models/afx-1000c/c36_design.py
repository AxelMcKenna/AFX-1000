"""C36 uses the routed C35 board with four substitutions and an updated legend."""

import shutil

import c35_design

from hardware.electronics.common.flat_schematic import generate

BASE = c35_design.BASE
ROOT = BASE / "c36"
POWER = ROOT / "power"
OLD = c35_design.POWER

VALUES = {
    "R39": ("0.039R 1%", "Vishay WSL0805R0390FEA candidate. Screen mounted transfer, 38 to 41.5 mOhm."),
    "R40": ("124k 1%", "Filter with C38. Use W.R28 lot. Include drift and leakage."),
    "R41": ("3.01k 0.1%", "Reference upper. Same loose lot as A.R58."),
    "R42": ("10k 0.1%", "Reference lower. Same loose lot as W.R21."),
}


def contract():
    parts = c35_design.contract()
    for p in parts:
        if p["ref"] in VALUES:
            p["part"], p["note"] = VALUES[p["ref"]]
    return parts


def pcb():
    text = (OLD / "power.kicad_pcb").read_text().replace('"C35 POWER"', '"C36 POWER"')
    for item in c35_design.contract():
        ref = item["ref"]
        if ref in VALUES:
            head, tail = text.split(f'(property "Reference" "{ref}"')
            marker = '(property "Value" "'
            prior = marker + item["part"] + '"'
            assert prior in tail.split('(property "Datasheet"')[0]
            tail = tail.replace(prior, marker + VALUES[ref][0] + '"', 1)
            text = head + f'(property "Reference" "{ref}"' + tail
    return text


def build():
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(OLD / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(OLD / "power.kicad_pro", POWER)
    (POWER / "power.kicad_pcb").write_text(pcb())
    generate(
        POWER,
        "C36W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C36 POWER / ENGINEERING HOLD / 5.1 V SEALED SUPPLY ONLY"),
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
