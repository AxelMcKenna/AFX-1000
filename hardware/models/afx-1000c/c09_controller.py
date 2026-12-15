"""LP5866 display and 40-bit snapshot input board. See c09/README.md for the loom."""

from pathlib import Path

from hardware.electronics.common.flat_schematic import generate

ROOT = Path(__file__).resolve().parent / "c09"
DEST = ROOT / "controller"


def build():
    parts = []

    def add(ref, value, fp, nets, names=None, source=""):
        split = (len(nets) + 1) // 2
        pins = [
            dict(
                number=str(i + 1),
                net=n,
                name=(names[i] if names else str(i + 1)),
                kind="passive",
                side="L" if i < split else "R",
            )
            for i, n in enumerate(nets)
        ]
        i = len(parts)
        parts.append(
            dict(
                ref=ref,
                part=value,
                footprint=fp,
                pins=pins,
                note="",
                source=source,
                x=101.6 + 152.4 * (i % 5),
                y=101.6 + 127 * (i // 5),
            )
        )

    V = "+3V3"
    G = "GND"
    clk = "SCLK"
    load = "SELECT_N"
    cols = [f"CS{i}" for i in range(16)]
    rows = [f"SW{i}" for i in range(6)]
    add(
        "U1",
        "LP5866RKPR",
        "Package_DFN_QFN:VQFN-40-1EP_5x5mm_P0.4mm_EP3.5x3.5mm",
        cols[:9]
        + rows
        + ["+5V"]
        + [None] * 5
        + cols[9:]
        + [None, None, G, "VCAP", "IFS", "VSYNC", clk, "MOSI", None, load, V, "+5V", G],
        cols[:9]
        + rows
        + ["VLED"]
        + ["NC"] * 5
        + cols[9:]
        + [
            "CS16",
            "CS17",
            "AGND",
            "VCAP",
            "IFS",
            "VSYNC",
            "SCLK",
            "MOSI",
            "MISO",
            "SS",
            "VIO_EN",
            "VCC",
            "EP",
        ],
        "https://www.ti.com/lit/ds/symlink/lp5866.pdf",
    )

    def hdr(num, title, links):
        add(
            "J" + str(num),
            title,
            f"Connector_PinHeader_2.54mm:PinHeader_1x{len(links):02d}_P2.54mm_Vertical",
            links,
        )

    hdr(1, "HOST", ["+5V", G, V, G, load, clk, G, "MOSI", "Q0", "VSYNC", G])
    hdr(2, "SINK A", cols[:9])
    hdr(3, "ROW", rows)
    hdr(4, "SINK B", cols[9:][::-1])
    for i in range(5):
        k = [f"K{8 * i + j:02d}" for j in range(8)] if i < 4 else [V, G, V, G, G, V, G, V]
        add(
            "U" + str(i + 2),
            "74HC165D,653",
            "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
            [load, clk, *k[:4], None, G, f"Q{i}", f"Q{i + 1}" if i < 4 else G, *k[4:], G, V],
            "PL CP D4 D5 D6 D7 Q7_N GND Q7 DS D0 D1 D2 D3 CE VCC".split(),
            "https://www.lcsc.com/product-detail/C5613.html",
        )
        if i < 4:
            # D7 first. Pins 3-6 are D4-D7 and 11-14 are D0-D3.
            p = parts[-1]["pins"]
            for a in (2, 10):
                values = [x["net"] for x in p[a : a + 4]]
                for item, value in zip(p[a : a + 4], values[::-1]):
                    item["net"] = value
            hdr(5 + i, "KEY " + str(i), [G] + k)
            for j in range(2):
                add(
                    "U" + str(7 + 2 * i + j),
                    "4D03WGJ0472T5E",
                    "Resistor_SMD:R_Array_Convex_4x0603",
                    k[4 * j : 4 * j + 4] + [V] * 4,
                    source="https://www.lcsc.com/product-detail/C1980.html",
                )
    for i, (name, v) in enumerate(
        [("+5V", "1uF"), ("+5V", "1uF"), ("VCAP", "1uF"), (V, "1nF"), ("+5V", "22uF 10V"), (V, "4.7uF")]
        + [(V, "100nF")] * 5,
        1,
    ):
        add(
            "C" + str(i),
            v,
            "Capacitor_SMD:C_" + ("1206_3216Metric" if i == 5 else "0805_2012Metric"),
            [name, G],
        )
    for i, (n, r) in enumerate([("IFS", V), (load, V), ("VSYNC", G), (clk, G), ("Q0", G)], 1):
        add("R" + str(i), "4.7k" if i == 1 else "47k", "Resistor_SMD:R_0603_1608Metric", [n, r])
    return parts


if __name__ == "__main__":
    generate(
        DEST,
        "C09",
        "matrix",
        build(),
        [(25.4, 20.32, "AFX-1000C C09  /  6 x 16 panel  /  3V3 logic  /  See C09 harness only")],
        page=(850, 1140),
        flags=[("GND", 76.2, 1104.9), ("+3V3", 228.6, 1104.9), ("+5V", 381, 1104.9)],
    )
    for f in (DEST / "bom.csv", DEST / "fp-lib-table"):
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
