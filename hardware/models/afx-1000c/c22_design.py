"""The C22 carrier supplies only the insert from a separate forced-PWM converter."""

import json
import shutil
from pathlib import Path

from hardware.electronics.common.flat_schematic import generate

ROOT = Path(__file__).resolve().parent / "c22"
OLD = ROOT.parent / "c14/power"
POWER = ROOT / "power"
CHIP = "https://www.ti.com/lit/ds/symlink/tps63000.pdf"
COIL = "https://datasheet.lcsc.com/datasheet/pdf/cdeaf11c37761d852f97ebb5746bffdf.pdf"


def contract():
    parts = json.loads((OLD / "components.json").read_text())
    by = {p["ref"]: p for p in parts}
    by["J3"]["pins"][0]["net"] = "REG5"
    by["J3"]["note"] = "Regulated stereo insert only. Pin 1 to A.J_PWR1.1."
    by["C11"]["note"] = "Screen effective 4.15 to 5.17 uF through timing swing, temperature and ageing."
    by["J4"].update(
        part="Direct 22 AWG tails",
        note="Do not populate header. Direct wires to P.J4 in order 1 to 4. Anchor to tray.",
    )

    def add(ref, value, fp, nets, source="", note="", names="1 2"):
        i = len(parts) - len(by)
        pins = [
            dict(
                number=str(j + 1),
                name=name,
                net=n,
                kind="passive",
                side="L" if j < len(nets.split()) // 2 else "R",
            )
            for j, (name, n) in enumerate(zip(names.split(), nets.split(), strict=True))
        ]
        parts.append(
            dict(
                ref=ref,
                part=value,
                footprint=fp,
                pins=pins,
                source=source,
                note=note,
                x=round(55.88 + 101.6 * (i % 5), 2),
                y=round(518.16 + 60.96 * (i // 5), 2),
            )
        )

    add(
        "U4",
        "TPS63000DRCR",
        "Package_SON:Texas_DRC0010J",
        "REG5 SW_B GND SW_A STAR5 VANA VANA VANA GND FB5 GND",
        CHIP,
        "DRC0010J. Connect pad 11 to PGND. Tie PS/SYNC to filtered VINA.",
        "VOUT L2 PGND L1 VIN EN PS_SYNC VINA GND FB EP",
    )
    add(
        "L1",
        "FXL0420-2R2-M",
        "Inductor_SMD:L_Sunlord_MWSA0402S",
        "SW_B SW_A",
        COIL,
        "2.2 uH. Cjiang p5 land pattern matches this library footprint. Use FXL0420-2R2-M.",
    )
    for i in range(12, 17):
        add(
            "C" + str(i),
            "10u 25V X5R",
            "Capacitor_SMD:C_0805_2012Metric",
            ("STAR5" if i < 14 else "REG5") + " GND",
            "https://www.lcsc.com/product-detail/C15850.html",
            "CL21A106KAYNNNE. Check useful capacitance at bias.",
        )
    add("C17", "100nF X7R 25V", "Capacitor_SMD:C_0805_2012Metric", "VANA GND")
    add("C18", "100pF C0G 50V", "Capacitor_SMD:C_0805_2012Metric", "REG5 FB5", note="Feedforward across R17.")
    for r, value, nets, part in [
        (16, "100 1%", "STAR5 VANA", "C22775"),
        (17, "22.1k 0.1%", "REG5 FB5", "C723484"),
        (18, "2.43k 0.1%", "FB5 GND", "C2075338"),
    ]:
        add(
            "R" + str(r),
            value,
            "Resistor_SMD:R_0603_1608Metric",
            nets,
            "https://www.lcsc.com/product-detail/" + part + ".html",
        )
    return parts


if __name__ == "__main__":
    POWER.mkdir(exist_ok=True, parents=True)
    shutil.copytree(OLD / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(OLD / "power.kicad_pro", POWER)
    generate(
        POWER,
        "C22W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C22 POWER / REVIEW / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / 5.05 V NOMINAL / U4 FORCED PWM / C18 ACROSS R17"),
        ],
        page=(550, 680),
        flags=[],
    )
    table = POWER / "fp-lib-table"
    table.write_text(table.read_text().replace("KICAD10_", "KICAD9_"))
    bom = POWER / "bom.csv"
    bom.write_text(bom.read_text())
