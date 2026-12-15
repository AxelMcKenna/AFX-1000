"""C26 prototype of an upstream, retained fault latch for the insert regulator."""

import shutil

import c25_design as previous

from hardware.electronics.common.flat_schematic import generate

ROOT = previous.ROOT.parent / "c26"
POWER = ROOT / "power"
FF = "https://www.ti.com/lit/ds/symlink/sn74hcs74.pdf"
COMP = "https://www.ti.com/lit/ds/symlink/tlv9022.pdf"
VREF = "https://www.ti.com/lit/ds/symlink/ref34.pdf"
OD = "https://www.lcsc.com/product-detail/C7828.html"


def contract():
    parts = previous.contract()
    u4 = next(p for p in parts if p["ref"] == "U4")
    assert (u4["pins"][5]["name"], u4["pins"][5]["net"]) == ("EN", "VANA")
    u4["pins"][5]["net"] = "REG_EN"
    u4["note"] += " Pin 6 pulls up through R30. Never bridge pins 6 and 7."
    r8 = next(p for p in parts if p["ref"] == "R8")
    r8.update(part="12k 1%", note="Drive U13 and both U3 inputs. Include U7 leakage.")
    r3 = next(p for p in parts if p["ref"] == "R3")
    r3.update(part="60.4k 1%", note="Limit U12 hold current. Check off-state leakage in circuit.")
    start = len(parts)

    def add(ref, part, footprint, nets, note, names="1 2", source=""):
        index = len(parts) - start
        nodes = nets.split()
        pins = [
            dict(
                number=str(i),
                name=name,
                net=None if net == "NC" else net,
                side="L" if i <= len(nodes) // 2 else "R",
                kind="passive",
            )
            for i, (name, net) in enumerate(zip(names.split(), nodes, strict=True), 1)
        ]
        parts.append(
            dict(
                ref=ref,
                part=part,
                footprint=footprint,
                pins=pins,
                note=note,
                source=source,
                x=round(55.88 + 101.6 * (index % 5), 2),
                y=round(822.96 + 55.88 * (index // 5), 2),
            )
        )

    add(
        "U8",
        "SN74HCS74PWR",
        "Package_SO:TSSOP-14_4.4x5mm_P0.65mm",
        "RESET_N GND GND BAD_N CUT NC GND NC UV_ARM READY_N GND GND RESET_N PROTECTED",
        "Schmitt inputs. Powered upstream of U1. Q1 holds a trip, Q2 records first READY.",
        "CLR1_N D1 CLK1 PRE1_N Q1 Q1_N GND Q2_N Q2 PRE2_N CLK2 D2 CLR2_N VCC",
        FF,
    )
    add(
        "U9",
        "TLV9022PWR",
        "Package_SO:TSSOP-8_3x3mm_P0.65mm",
        "BAD_N OV_IN REF25 GND UV_IN UV_REF BAD_N PROTECTED",
        "Both outputs open drain. Never fit push-pull TLV9032. Sense REG5 independently of FB5.",
        "OUT1 IN1_N IN1_P VEE IN2_P IN2_N OUT2 VCC",
        COMP,
    )
    add(
        "U10",
        "REF3425IDBVR",
        "Package_TO_SOT_SMD:SOT-23-6",
        "GND GND PROTECTED PROTECTED REF25 REF25",
        "Tie force and sense locally. Use the non-T pinout.",
        "GND_F GND_S EN IN OUT_S OUT_F",
        VREF,
    )
    add(
        "U13",
        "SN74LVC1G14DCKR",
        "Package_TO_SOT_SMD:SOT-353_SC-70-5",
        "NC READY GND READY_N PROTECTED",
        "Schmitt inverter. Level-set U8 second channel while READY is high.",
        "NC A GND Y VCC",
        "https://www.ti.com/lit/ds/symlink/sn74lvc1g14.pdf",
    )
    for name, output in (("U11", "REG_EN"), ("U12", "DUMP")):
        add(
            name,
            "SN74LVC1G06DCKR",
            "Package_TO_SOT_SMD:SOT-353_SC-70-5",
            "NC KILL GND " + output + " PROTECTED",
            "Inverting open drain. Check DCK orientation.",
            "NC A GND Y VCC",
            OD,
        )
    for ref, part, nets, note in (
        (22, "10k 0.1%", "REG5 OV_IN", "OV upper. Include drift within 0.2%."),
        (23, "8.96k 0.1%", "OV_IN GND", "OV lower. Include drift within 0.2%."),
        (24, "100k 1%", "REG5 UV_IN", "Separate low voltage sense."),
        (25, "100k 1%", "UV_IN GND", "UV lower."),
        (26, "1M 1%", "PROTECTED UV_IN", "Keep UV sense positive while disarmed."),
        (27, "180k 1%", "UV_ARM UV_REF", "U8 Q2 high after READY."),
        (28, "124k 1%", "UV_REF GND", "UV threshold."),
        (29, "2.49k 1%", "PROTECTED BAD_N", "Open drain pull-up."),
        (30, "68.1k 1%", "VANA REG_EN", "Pull up U4 EN only."),
        (31, "220 1%", "ON DUMP", "Check discharge pulse rating."),
        (32, "33k 1%", "RUN RESET_N", "Reset memory on manual off."),
        (33, "47 1%", "CUT KILL", "Series damping at U8.5. Confirm both receivers with a scope."),
    ):
        add("R" + str(ref), part, "Resistor_SMD:R_0603_1608Metric", nets, note)
    for ref, net, note in (
        (20, "PROTECTED", "U8 bypass."),
        (21, "PROTECTED", "U9 bypass."),
        (22, "PROTECTED", "U10 bypass."),
        (23, "REF25", "U10 output. Verify effective 0.1 to 10 uF."),
        (31, "PROTECTED", "U11 bypass."),
        (32, "PROTECTED", "U12 bypass."),
        (33, "PROTECTED", "U13 bypass."),
        (24, "RESET_N", "Reset memory. Verify 80 to 120 nF through swing."),
    ):
        add(
            "C" + str(ref),
            "1u 16V X7R" if ref == 23 else "100nF X7R 25V",
            "Capacitor_SMD:C_0805_2012Metric",
            net + " GND",
            note,
        )
    for ref in range(25, 31):
        add(
            "C" + str(ref),
            "10u 25V X5R",
            "Capacitor_SMD:C_0805_2012Metric",
            "REG5 GND",
            "CL21A106KAYNNNE. Verify total effective bank after bias, temperature and ageing.",
            source="https://www.lcsc.com/product-detail/C15850.html",
        )
    return parts


if __name__ == "__main__":
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(previous.POWER / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(previous.POWER / "power.kicad_pro", POWER)
    generate(
        POWER,
        "C26W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C26 POWER / ENGINEERING HOLD / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 PIN 6 VIA R30 / FORCED PWM / R15 1.30k"),
            (20.32, 675.64, "U5 CODE 6 / U6 CLEAR_N = !ARMED OR FAULT_N / U7 ADJUSTABLE RESET"),
            (20.32, 789.94, "REG5 WINDOW TRIP / U8-U10 POWERED AHEAD OF U1 / RESET VIA SW1"),
        ],
        page=(550, 1140),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))
