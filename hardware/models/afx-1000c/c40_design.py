"""Generate the C40 power variant. Only the front legend and three values change."""

import shutil

import c37_design

from hardware.electronics.common.flat_schematic import generate

BASE = c37_design.BASE
ROOT = BASE / "c40"
POWER = ROOT / "power"
OLD = c37_design.POWER
VALUES = {
    "R40": ("365k 1%", "C40. Same lot as R36. Verify 1.5% total error including drift."),
    "R41": ("10k 0.1%", "C40 upper divider. Use R21 lot. Verify 0.2% total error."),
    "R42": ("10k 0.1%", "C40 lower divider. Use R21 lot. Verify 0.2% total error."),
    "C38": ("100nF X7R 25V", "C40. Check 90-110 nF effective at bias over temperature and life."),
}


def contract():
    parts = c37_design.contract()
    for p in parts:
        if p["ref"] in VALUES:
            p["part"], p["note"] = VALUES[p["ref"]]
    return parts


def pcb():
    text = (OLD / "power.kicad_pcb").read_text()
    assert text.count('"C37D POWER S2"') == 1
    text = text.replace('"C37D POWER S2"', '"C40 POWER S2"')
    for ref in ("R40", "R41", "R42"):
        start = f'(property "Reference" "{ref}"'
        assert text.count(start) == 1
        head, tail = text.split(start)
        marker = '(property "Value" "'
        prior = marker + c37_design.VALUES[ref][0] + '"'
        assert prior in tail.split('(property "Datasheet"')[0]
        text = head + start + tail.replace(prior, marker + VALUES[ref][0] + '"', 1)
    return text


def build():
    POWER.mkdir(parents=True, exist_ok=True)
    lib = "RMX_C12.pretty"
    shutil.copytree(OLD / lib, POWER / lib, dirs_exist_ok=True)
    shutil.copy(OLD / "power.kicad_pro", POWER)
    (POWER / "power.kicad_pcb").write_text(pcb())
    generate(
        POWER,
        "C40W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C40 POWER S2 / C39 INSERT ONLY / ENGINEERING HOLD"),
            (20.32, 25.4, "CAPTIVE 5.1 V SUPPLY / J4 DIRECT TAILS / J3 INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 PIN 6 VIA R30 / FORCED PWM / R15 1.30k"),
            (20.32, 675.64, "U5 CODE 6 / U6 CLEAR_N = !ARMED OR FAULT_N / U7 ADJUSTABLE RESET"),
            (
                20.32,
                789.94,
                "REG5 WINDOW / READY FALL TRIP / U15 LATCH / UV ON INSERT5 / UNPLUG TO ISOLATE",
            ),
            (
                20.32,
                1318.26,
                "C39 ONLY / 115 mA RUN / R40 365k / R41 = R42 = 10k / C38 EFFECTIVE 90-110 nF",
            ),
        ],
        page=(550, 1626),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))


if __name__ == "__main__":
    build()
