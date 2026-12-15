"""C29 insert branch with a dedicated latch-off load switch."""

import shutil

import c28_design as previous

from hardware.electronics.common.flat_schematic import generate

ROOT = previous.ROOT.parent / "c29"
POWER = ROOT / "power"


def contract():
    parts = previous.contract()
    p = {r["ref"]: r for r in parts}
    p["J3"]["pins"][0]["net"] = p["R24"]["pins"][0]["net"] = "INSERT5"
    p["J3"]["note"] = "W.U15 protected feed to A.J_PWR1.1 only."
    p["R24"]["note"] = "Downstream undervoltage sense. R22 stays on REG5."

    def add(ref, base, x, nets, note, part=None):
        obj = dict(p[base], ref=ref, x=x, y=1270.0, note=note)
        obj["pins"] = [dict(pin, net=net) for pin, net in zip(obj["pins"], nets, strict=True)]
        if part:
            obj["part"] = part
        parts.append(obj)

    add(
        "U15",
        "U2",
        157.48,
        ["REG5", "GND", "REG5", None, "INSERT_ILIM", "INSERT5"],
        "Latch-off -1 suffix mandatory. Pin 4 open drain left open. Never swap with U2.",
        "TPS2553DBVR-1",
    )
    add("R38", "R3", 259.08, ["INSERT_ILIM", "GND"], "Screen R38 within 0.2% including drift.", "64.9k 0.1%")
    add("C35", "C31", 462.28, ["INSERT5", "GND"], "U15 output bypass. A.C500 is across the harness.")
    return parts


if __name__ == "__main__":
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(previous.POWER / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(previous.POWER / "power.kicad_pro", POWER)
    generate(
        POWER,
        "C29W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C29 POWER / ENGINEERING HOLD / 5.1 V SEALED SUPPLY ONLY"),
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
