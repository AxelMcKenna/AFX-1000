"""One bare-board order populates all four sections of the F06 control surface."""

import json
from pathlib import Path

from hardware.electronics.common.flat_schematic import generate

HERE = Path(__file__).resolve().parent
OUT = HERE / "c07/tile"


def build():
    parts = []
    for i, design in enumerate(["led_driver", "control_inputs"]):
        source = HERE.parents[1] / "electronics" / design / "components.json"
        p = next(c for c in json.loads(source.read_text()) if c["ref"] == "U1")
        p.update(ref=f"U{i + 1}", note="Omit U2 on tile 3" if i else "3.3V logic, 5V LED anodes")
        for pin in p["pins"]:
            n = pin["net"]
            if n == "AGND":
                n = "GND"
            if i == 0 and n:
                n = (
                    n.replace("_5V", "")
                    .replace("5V_DIG", "+3V3")
                    .replace("SERIAL_0", "SOUT")
                    .replace("IREF_0", "IREF")
                )
            if i and pin["name"] in ("A0", "A1"):
                n = pin["name"]
            pin["net"] = {"V3V3_IO": "+3V3", "CONTROL_RESET_N": "RESET_N"}.get(n, n)
        parts.append(p)

    def add(ref, part, footprint, nets):
        pins = [
            dict(
                number=str(j + 1),
                name=str(j + 1),
                net=n,
                kind="passive",
                side="L" if j * 2 < len(nets) else "R",
            )
            for j, n in enumerate(nets)
        ]
        parts.append(dict(ref=ref, part=part, pins=pins, footprint=footprint, note="", source=""))

    def header(i, label, nets):
        add(
            "J" + str(i),
            label,
            "Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical" % len(nets),
            nets,
        )

    header(1, "LED A", ["+5V"] + [f"LED_{n:02}" for n in range(12)])
    header(2, "LED B", ["+5V"] + [f"LED_{n:02}" for n in range(23, 11, -1)])
    header(3, "BUS", "+5V GND +3V3 GND BLANK CLOCK DATA LATCH SOUT GND SCL SDA RESET_N A0 A1".split())
    header(4, "KEYS", ["GND"] + [f"CONTROL_{n:02}" for n in range(14)])
    add("R1", "16.5k 1%", "Resistor_SMD:R_0603_1608Metric", ["IREF", "GND"])
    add("R2", "47k", "Resistor_SMD:R_0603_1608Metric", ["+3V3", "BLANK"])
    for i, rail in enumerate(["+3V3", "+3V3", "+5V", "+3V3"]):
        add(
            f"C{i + 1}",
            "100nF 16V" if i < 2 else "4.7uF 16V",
            "Capacitor_SMD:C_0805_2012Metric",
            [rail, "GND"],
        )
    for i, p in enumerate(parts):
        p.update(x=76.2 + 139.7 * (i % 3), y=88.9 + 119.38 * (i // 3))
    return parts


if __name__ == "__main__":
    generate(
        OUT,
        "C07T",
        "tile",
        build(),
        [(25.4, 17.78, "AFX-1000C C07 / tile 0..3. Strap A1:A0 in loom. No U2 on tile 3.")],
        page=(450, 525),
        flags=[(n, 76.2 + 127 * i, 505.46) for i, n in enumerate(["GND", "+3V3", "+5V"])],
    )
    for name in ["bom.csv", "fp-lib-table"]:
        f = OUT / name
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
