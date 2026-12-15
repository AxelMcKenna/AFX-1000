"""C33 preserves C29 copper and changes three orderable values."""

import shutil

import c29_design as previous
from c33_fault import DIVIDER, ROOT

from hardware.electronics.common.flat_schematic import generate

POWER = ROOT / "power"
VALUES = dict(R22="12.6k 0.1%", R23="11.3k 0.1%", U5="LTC6994IS6-1#WTRMPBF")


def contract():
    parts = previous.contract()
    for p in parts:
        if p["ref"] in VALUES:
            p["part"] = VALUES[p["ref"]]
    assert tuple(float(VALUES[r].split("k")[0]) * 1000 for r in ("R22", "R23")) == DIVIDER
    return parts


def layout():
    text = (previous.POWER / "power.kicad_pcb").read_text()
    for ref, value in VALUES.items():
        old = next(p["part"] for p in previous.contract() if p["ref"] == ref)
        start = text.index(f'(property "Reference" "{ref}"')
        i = text.index('(property "Value" "', start) + len('(property "Value" "')
        assert text[i:].startswith(old + '"')
        text = text[:i] + value + text[i + len(old) :]
    assert text.count("C29 POWER") == 1
    return text.replace("C29 POWER", "C33 POWER")


def build():
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(previous.POWER / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(previous.POWER / "power.kicad_pro", POWER)
    generate(
        POWER,
        "C33W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C33 POWER / ENGINEERING HOLD / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 PIN 6 VIA R30 / FORCED PWM / R15 1.30k"),
            (20.32, 675.64, "U5 CODE 6 / U6 CLEAR_N = !ARMED OR FAULT_N / U7 ADJUSTABLE RESET"),
            (20.32, 789.94, "REG5 WINDOW / READY FALL TRIP / U15 LATCH / UV ON INSERT5 / UNPLUG TO ISOLATE"),
        ],
        page=(550, 1326),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))

    (POWER / "power.kicad_pcb").write_text(layout())
    for name in ("probes.svg", "protection.svg", "wires.csv", "wiring.html", "capture.py", "tones.py"):
        s = (previous.ROOT / name).read_text()
        s = s.replace("C29 power board", "C33 power board").replace("C29 protection", "C33 protection")
        if name in ("wiring.html", "capture.py"):
            s = s.replace("C29", "C33")
        (ROOT / name).write_text(s)


if __name__ == "__main__":
    build()
