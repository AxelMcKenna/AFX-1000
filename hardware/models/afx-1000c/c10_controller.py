"""C10. Electrical contract for the single, removable front panel."""

import csv
from pathlib import Path

import c09_controller as matrix
from c09_mechanical import leds

from hardware.electronics.common.flat_schematic import generate

ROOT = Path(__file__).resolve().parent / "c10"
DEST = ROOT / "controller"
G, V = "GND", "+3V3"
mounts = [
    (17, 13),
    (87, 11),
    (157, 10),
    (212, 12),
    (267, 12),
    (319, 29),
    (28, 72),
    (82, 73),
    (142, 84),
    (210, 68),
    (260, 86),
    (317, 97),
    (16, 146),
    (62, 135),
    (154, 134),
    (214, 143),
    (264, 138),
    (316, 143),
]
outline = [
    (4, 12),
    (12, 12),
    (12, 4),
    (173, 4),
    (173, 12),
    (198, 12),
    (198, 4),
    (322, 4),
    (322, 11),
    (330, 11),
    (330, 145),
    (322, 145),
    (322, 153),
    (199, 153),
    (199, 145),
    (173, 145),
    (173, 153),
    (12, 153),
    (12, 145),
    (4, 145),
]


def build():
    old = matrix.build()
    parts = [p for p in old if not p["ref"].startswith("J")]
    header = {
        f"{p['ref']}.{pin['number']}": pin["net"]
        for p in old
        for pin in p["pins"]
        if p["ref"].startswith("J")
    }

    def add(ref, value, fp, nets, names=None, source=""):
        pins = [
            dict(
                number=str(i + 1),
                net=n,
                name=names[i] if names else str(i + 1),
                kind="passive",
                side="L" if i < (len(nets) + 1) // 2 else "R",
            )
            for i, n in enumerate(nets)
        ]
        parts.append(dict(ref=ref, part=value, footprint=fp, pins=pins, note="", source=source))

    def res(i, value, a, b):
        add("R" + str(i), value, "Resistor_SMD:R_0603_1608Metric", [a, b])

    def cap(i, value, a, b=G):
        add("C" + str(i), value, "Capacitor_SMD:C_0805_2012Metric", [a, b])

    aud = ["ADC_L", "ADC_R", "DAC_L", "DAC_R", G]
    relay = ["D13", "D26", "D28", "D14", V, G]
    seed = (
        ["D0"]
        + [None] * 6
        + ["D7", "D8", "Q0", "D10", "SCL", "SDA", "D13", "D14"]
        + aud
        + ["+3V3A"]
        + [f"D{i}" for i in range(15, 27)]
        + ["VSYNC", "D28", None, None, V, "VIN5", G]
    )
    assert len(seed) == 40
    add(
        "A1",
        "Seed3 65MB socket",
        "Module:Electrosmith_Daisy_Seed",
        seed,
        [f"D{i}" for i in range(15)]
        + aud[:4]
        + ["AGND", "3V3A"]
        + [f"D{i}" for i in range(15, 31)]
        + ["3V3D", "VIN", "DGND"],
    )
    for title, nets in [
        ("DRY", ["MANUAL_N", V]),
        ("DC", ["VIN5", G, "+5V", G]),
        ("AUDIO", aud),
        ("RELAY", relay),
    ]:
        n = len(nets)
        add(f"J{n}", title, f"Connector_JST:JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical", nets)
    for i, n in enumerate(["SELECT_N", "SCLK", "MOSI"]):
        res(6 + i, "33", ["D7", "D8", "D10"][i], n)
    for i, n in enumerate(["SCL", "SDA"]):
        res(9 + i, "2.2k", n, V)
    res(11, "75k 1%", "REXT", G)
    add(
        "U15",
        "MPR121QR2",
        "Package_DFN_QFN:QFN-20-1EP_3x3mm_P0.4mm_EP1.65x1.65mm",
        [None, "SCL", "SDA", G, "VREG", G, "REXT"] + [f"E{i}" for i in range(8)] + [None] * 4 + [V, G],
        "IRQ SCL SDA ADDR VREG VSS REXT ELE0 ELE1 ELE2 ELE3 ELE4 ELE5 ELE6 ELE7 ELE8 ELE9 ELE10 ELE11 VDD EP".split(),
    )
    cap(12, "100nF", "VREG")
    cap(13, "100nF", V)
    for i in range(8):
        add(f"E{i + 1}", "X-PAD", "RMX_C10:Masked_8x13", [f"E{i}"])
    add(
        "U16",
        "AS5600-ASOT",
        "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
        [V, V, None, G, None, "SDA", "SCL", G],
        "VDD5V VDD3V3 OUT GND PGO SDA SCL DIR".split(),
    )
    cap(14, "100nF", V)
    cap(15, "1uF", V)
    for i in range(10):
        w = f"W{i + 1}"
        add(
            f"P{i + 1}",
            "RK09K1130AAU",
            "RMX_C10:RK09K",
            [G, w, "+3V3A", None, None],
            ["CCW", "WIPER", "CW", "TAB1", "TAB2"],
        )
        parts[-1]["pins"][-2]["number"] = "MP1"
        parts[-1]["pins"][-1]["number"] = "MP2"
        res(12 + i, "1k", w, seed[21 + i])
        cap(16 + i, "10nF", seed[21 + i])
    for i in range(29):
        k = f"K{i:02}"
        add(f"S{i + 1}", "KH-6X6X5H-STM", "RMX_C10:KH_6x6_5", [k, G], ["AB", "CD"])
    for i, (v, nets) in enumerate(
        [
            ("SS12D07VG4", ["K29", G, None]),
            ("SS12D07VG4", ["D25", G, None]),
            ("MSS22D18G2", [None, "MANUAL_N", V, "D0", G, None]),
            ("SS13D07VG4", [G, "K30", None, "K31"]),
        ]
    ):
        add(f"S{i + 30}", v, "RMX_C10:" + v, nets)
    with (matrix.ROOT / "panel.csv").open() as file:
        channels = {
            int(r["index"]): [header[r["source"]], header[r["return_or_feed"].split()[-1]]]
            for r in csv.DictReader(file)
            if r["function"] == "LED"
        }
    for i in leds:
        add(f"D{i + 1}", "KT-0805Y", "LED_SMD:LED_0805_2012Metric", channels[i], ["K", "A"])
    for i in range(3):
        seg = [channels[69 + i * 8 + j] for j in range(8)]
        assert len(set(r for c, r in seg)) == 1
        add(
            f"DS{i + 1}",
            "SM410561N",
            "RMX_C10:SM410561N",
            [seg[j][0] if j >= 0 else seg[0][1] for j in [4, 3, -1, 2, 7, 1, 0, -1, 5, 6]],
            "e d A c DP b a A f g".split(),
        )
    for i, p in enumerate(parts):
        p["x"] = 76.2 + 127 * (i % 12)
        p["y"] = 101.6 + 127 * (i // 12)
    return parts


if __name__ == "__main__":
    generate(
        DEST,
        "C10",
        "panel",
        build(),
        [(25.4, 20.32, "AFX-1000C C10  /  PANEL  /  C08 INSERT ONLY  /  A1 AND J ON BACK")],
        page=(1550, 2050),
        flags=[(G, 76.2, 2019.3), (V, 228.6, 2019.3), ("+5V", 381, 2019.3)],
    )
    f = DEST / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
