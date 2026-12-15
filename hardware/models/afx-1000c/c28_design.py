"""Independent insert arming and falling READY capture on the C28 power carrier."""

import shutil

import c27_design as previous

from hardware.electronics.common.flat_schematic import generate

ROOT = previous.ROOT.parent / "c28"
POWER = ROOT / "power"


def contract():
    parts = previous.contract()
    p = {r["ref"]: r for r in parts}
    p["U13"]["note"] = (
        "Dual Schmitt, TI Figure 4-1 and TI SCEM252 DCK pin map. Pin 2 ground and pin 3 input 2A."
    )
    r, c = p["R34"], p["C34"]
    r.update(part="6.81k 1%", note="RUN filter. Verify 1.5% including drift.")
    r["pins"][1]["net"] = c["pins"][0]["net"] = "FILTERED_RUN"
    c["note"] = "CL21A106KAYNNNE. U14 bypass and switch filter. Verify effective 5 to 12 uF."
    parts.append(
        dict(
            r,
            ref="R35",
            part="68.1k 1%",
            x=462.28,
            y=1158.24,
            pins=[
                dict(pin, net=net) for pin, net in zip(r["pins"], ["FILTERED_RUN", "DEADLINE"], strict=True)
            ],
            note="U14 open-drain pull-up. Same lot as R20. Verify 1.5% including drift.",
        )
    )
    parts.append(
        dict(
            ref="U14",
            part="TLV803EA29DCKR",
            footprint="Package_TO_SOT_SMD:SOT-323_SC-70",
            pins=[
                dict(number=str(i), name=name, net=net, side="L" if i < 3 else "R", kind="passive")
                for i, (name, net) in enumerate(
                    [("GND", "GND"), ("RESET_N", "DEADLINE"), ("VDD", "FILTERED_RUN")], 1
                )
            ],
            note="DCK marking 39A, pin 1 ground. Open-drain 2.93 V, 200 ms. No pinout or delay substitutions.",
            source="https://www.ti.com/lit/ds/symlink/tlv803e.pdf",
            x=55.88,
            y=1214.12,
        )
    )
    p["U1"]["pins"][0]["net"] = "MAIN_EN"
    p["R4"].update(part="150k 1%", note="Keep ON within the enable range at maximum adapter voltage.")
    parts.append(
        dict(
            r,
            ref="R36",
            part="365k 1%",
            x=157.48,
            y=1214.12,
            pins=[dict(pin, net=net) for pin, net in zip(r["pins"], ["ON", "MAIN_EN"], strict=True)],
            note="Series isolation of U1 pin 1. Verify leakage, contamination and noise.",
        )
    )
    p["U8"]["pins"][12]["net"] = "ARM_KEEP"
    parts.append(
        dict(
            p["R32"],
            ref="R37",
            x=259.08,
            y=1214.12,
            pins=[dict(pin, net=net) for pin, net in zip(r["pins"], ["STAR5", "ARM_KEEP"], strict=True)],
            note="Keep UV armed while STAR5 is alive through a switch tap. Check backfeed and logic margins.",
        )
    )
    return parts


if __name__ == "__main__":
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(previous.POWER / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(previous.POWER / "power.kicad_pro", POWER)
    generate(
        POWER,
        "C28W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C28 POWER / ENGINEERING HOLD / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 PIN 6 VIA R30 / FORCED PWM / R15 1.30k"),
            (20.32, 675.64, "U5 CODE 6 / U6 CLEAR_N = !ARMED OR FAULT_N / U7 ADJUSTABLE RESET"),
            (20.32, 789.94, "REG5 WINDOW / READY FALL TRIP / U14 TIMED UV ARM / UNPLUG TO ISOLATE"),
        ],
        page=(550, 1270),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))
