"""Independent insert arming and falling READY capture on the C27 power carrier."""

import shutil

import c26_design as previous

from hardware.electronics.common.flat_schematic import generate

ROOT = previous.ROOT.parent / "c27"
POWER = ROOT / "power"


def contract():
    parts = previous.contract()
    p = {r["ref"]: r for r in parts}
    for ref, number, net in [("U8", 2, "PROTECTED"), ("U8", 3, "READY_N"), ("U8", 10, "ARM_N")]:
        p[ref]["pins"][number - 1]["net"] = net
    p["U8"]["note"] = (
        "Q1 retains BAD_N low events and rising READY_N. Q2 arms UV from ARM_N independently of READY."
    )
    u = p["U13"]
    u.update(
        part="SN74LVC2G14DCKR",
        footprint="Package_TO_SOT_SMD:SOT-363_SC-70-6",
        note="Dual Schmitt. Use pin labels in TI Fig 4-1. Confirm pin 2 ground, pin 3 input with manufacturer before release.",
        source="https://www.ti.com/lit/ds/symlink/sn74lvc2g14.pdf",
    )
    u["pins"] = [
        dict(number=str(i), name=name, net=net, side="L" if i <= 3 else "R", kind="passive")
        for i, (name, net) in enumerate(
            zip(
                "1A GND 2A 2Y VCC 1Y".split(),
                "READY GND DEADLINE ARM_N PROTECTED READY_N".split(),
                strict=True,
            ),
            1,
        )
    ]
    for ref, base, x, nets, note in [
        ("R34", "R32", 259.08, ("RUN", "DEADLINE"), "Independent UV arm delay. Verify 1.5% total."),
        (
            "C34",
            "C30",
            360.68,
            ("DEADLINE", "GND"),
            "CL21A106KAYNNNE. Verify 5 to 12 uF effective over the timing swing.",
        ),
    ]:
        q = dict(p[base], ref=ref, x=x, y=1158.24, note=note)
        if ref == "R34":
            q["part"] = "28.7k 1%"
        q["pins"] = [dict(pin, net=net) for pin, net in zip(q["pins"], nets, strict=True)]
        parts.append(q)
    return parts


if __name__ == "__main__":
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(previous.POWER / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(previous.POWER / "power.kicad_pro", POWER)
    generate(
        POWER,
        "C27W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C27 POWER / ENGINEERING HOLD / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 PIN 6 VIA R30 / FORCED PWM / R15 1.30k"),
            (20.32, 675.64, "U5 CODE 6 / U6 CLEAR_N = !ARMED OR FAULT_N / U7 ADJUSTABLE RESET"),
            (20.32, 789.94, "REG5 WINDOW / READY FALL TRIP / R34 C34 INDEPENDENT UV ARM / UNPLUG TO ISOLATE"),
        ],
        page=(550, 1220),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))
