"""C24 adds a ratiometric fault comparator to the C23 latch."""

import shutil

import c23_design as previous

from hardware.electronics.common.flat_schematic import generate

ROOT = previous.ROOT.parent / "c24"
POWER = ROOT / "power"
TLV = "https://www.ti.com/lit/ds/symlink/tlv7011.pdf"


def contract():
    parts = previous.contract()
    (r14,) = [p for p in parts if p["ref"] == "R14"]
    assert r14["pins"][1]["net"] == "CLEAR_N"
    r14["pins"][1]["net"] = "TIME_IN"
    r14["note"] = "Limit U5 input clamp current when STAR5 falls faster than C11."

    def add(ref, value, footprint, nets, names, source, note, x):
        pins = [
            dict(
                number=str(idx),
                name=name,
                net=net,
                kind="passive",
                side="L" if idx <= len(nets.split()) // 2 else "R",
            )
            for idx, (name, net) in enumerate(zip(names.split(), nets.split(), strict=True), 1)
        ]
        parts.append(
            dict(ref=ref, part=value, footprint=footprint, pins=pins, source=source, note=note, x=x, y=703.58)
        )

    add(
        "U5",
        "TLV7011DBVR",
        "Package_TO_SOT_SMD:SOT-23-5",
        "CLEAR_N GND TIME_IN TIME_REF STAR5",
        "OUT VEE IN_P IN_N VCC",
        TLV,
        "Push-pull, DBV only. Mark 1IC2. Pin 1 to U3.5. Verify power-up and trip window.",
        55.88,
    )
    add(
        "C19",
        "100nF X7R 25V",
        "Capacitor_SMD:C_0805_2012Metric",
        "STAR5 GND",
        "1 2",
        "",
        "U5 bypass.",
        157.48,
    )
    add(
        "R19",
        "100k 1%",
        "Resistor_SMD:R_0603_1608Metric",
        "STAR5 TIME_REF",
        "1 2",
        "https://www.lcsc.com/product-detail/C25803.html",
        "0603WAF1003T5E. Include drift within 1.5%.",
        259.08,
    )
    add(
        "R20",
        "36.5k 0.1%",
        "Resistor_SMD:R_0603_1608Metric",
        "TIME_REF GND",
        "1 2",
        "https://www.lcsc.com/product-detail/C861352.html",
        "RT0603BRD0736K5L. Include drift within 0.2%.",
        360.68,
    )
    return parts


if __name__ == "__main__":
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(previous.POWER / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(previous.POWER / "power.kicad_pro", POWER)
    generate(
        POWER,
        "C24W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C24 POWER / REVIEW / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 FORCED PWM / R5 54.9k / R10 100k / R15 1.30k"),
            (20.32, 675.64, "U5 PUSH-PULL / TRIP AT 0.267 x STAR5 / R14 INPUT PROTECTION"),
        ],
        page=(550, 750),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))
