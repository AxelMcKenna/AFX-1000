"""Electrical contract for C11. The editable, routed PCB is a separate layout master."""

import json
from pathlib import Path

from hardware.electronics.common.flat_schematic import generate

ROOT = Path(__file__).resolve().parent / "c11"
PCB = ROOT / "power"
G = "GND"
V = "STAR5"


def build():
    parts = []

    def part(ref, value, fp, nets, names="", source="", nums=None, note=""):
        numbers = nums or [str(i + 1) for i in range(len(nets))]
        pins = [
            dict(number=k, name=n, net=v, kind="passive", side="L" if i < (len(nets) + 1) // 2 else "R")
            for i, (k, n, v) in enumerate(zip(numbers, names.split() or numbers, nets, strict=True))
        ]
        i = len(parts)
        parts.append(
            dict(
                ref=ref,
                part=value,
                footprint=fp,
                pins=pins,
                source=source,
                note=note,
                x=55.88 + (i % 5) * 101.6,
                y=55.88 + (i // 5) * 55.88,
            )
        )

    def cap(i, val, a, b=G, size="0805_2012"):
        part("C" + str(i), val, "Capacitor_SMD:C_" + size + "Metric", [a, b])

    def res(i, val, a, b, size="0805_2012"):
        part("R" + str(i), val, "Resistor_SMD:R_" + size + "Metric", [a, b])

    usb = "USB5"
    raw = "FUSED"
    safe = "PROTECTED"
    part(
        "J1",
        "USB4125-GF-A",
        "Connector_USB:USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal",
        ["CC1", "CC2", usb, usb, G, G, G],
        "CC1 CC2 VBUS VBUS GND GND SHELL",
        "https://gct.co/files/drawings/usb4125.pdf",
        "A5 B5 A9 B9 A12 B12 S1".split(),
        "Only the captive 5.1 V 3 A adapter. No PD, no service data.",
    )
    res(1, "5.1k 1%", "CC1", G)
    res(2, "5.1k 1%", "CC2", G)
    part(
        "F1",
        "046702.5NR",
        "Fuse:Fuse_1206_3216Metric",
        [usb, raw],
        note="2.5 A fast acting. Verify exact suffix, cold resistance and surge curve.",
    )
    part(
        "Q1",
        "AO4409",
        "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
        [safe] * 3 + [G] + [raw] * 4,
        "S S S G D D D D",
        "https://www.aosmd.com/sites/default/files/res/datasheets/AO4409.pdf",
        note="Body diode from fuse to protected rail. Reverse polarity only.",
    )
    part(
        "SW1",
        "JS202011AQN",
        "Button_Switch_THT:SW_CK_JS202011AQN_DPDT_Angled",
        [safe, "RUN", G, None, None, None],
        note="Logic switch only. Second pole unused.",
    )
    res(3, "47k 1%", "RUN", "ON")
    res(4, "470k 1%", "ON", G)
    cap(1, "1u 16V X7R", "ON")
    cap(2, "4.7u 16V X7R", safe)
    part(
        "U1",
        "TPS22975DSGR",
        "Package_DFN_QFN:DFN-8-1EP_2x2mm_P0.5mm_EP0.9x1.6mm",
        [safe, safe, "ON", safe, G, "CT", V, V, G],
        "IN IN ON BIAS GND CT OUT OUT EP",
        "https://www.ti.com/lit/ds/symlink/tps22975.pdf",
        note="DSG thermal pad to GND. Review paste window before reflow.",
    )
    cap(3, "10n 50V C0G", "CT")
    cap(4, "4.7u 16V X7R", V)
    part(
        "J4",
        "B4B-XH-A",
        "Connector_JST:JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical",
        [V, G, V, G],
        "SEED RTN LED RTN",
        note="1:1 straight through to C10 panel J4.",
    )
    part("J3", "B2B-PH-K", "Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", [V, G], "INSERT RTN")
    part(
        "U2",
        "TPS2553DBVR",
        "Package_TO_SOT_SMD:SOT-23-6",
        [V, G, "BOOST_EN", "FAULT_N", "ILIM", "BOOST5"],
        "IN GND EN FAULT_N ILIM OUT",
        "https://www.ti.com/lit/ds/symlink/tps2553.pdf",
        note="Use constant current version. External sustained fault latch.",
    )
    res(5, "49.9k 1%", "ILIM", G)
    cap(5, "1u 16V X7R", V)
    cap(6, "100n 16V X7R", "BOOST5")
    part(
        "C7",
        "47u 10V",
        "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
        ["BOOST5", G],
        note="Positive pad 1. Height <= 12 mm.",
    )
    part(
        "A1",
        "Pololu U3V9F24",
        "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
        ["BOOST5", G, "RAW24"],
        "VIN GND VOUT",
        "https://www.pololu.com/product/5588",
        note="Component face up. Module projects LEFT from pins. Short soldered posts.",
    )
    res(6, "10R 1% pulse 1W", "RAW24", "MID24", "2512_6332")
    part(
        "C8",
        "220u 50V",
        "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
        ["MID24", G],
        note="Positive pad 1. Height <= 16 mm.",
    )
    res(7, "10R 1% pulse 1W", "MID24", "LINE24", "2512_6332")
    part(
        "J24",
        "B3B-PH-K",
        "Connector_JST:JST_PH_B3B-PH-K_1x03_P2.00mm_Vertical",
        ["LINE24", None, G],
        "A24 NC RTN",
    )
    # Schmitt NANDs A and B store a sustained fault. C and D gate startup.
    part(
        "U3",
        "SN74HC132DR",
        "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
        [
            "READY",
            "TRIP",
            "OK",
            "OK",
            "CLEAR_N",
            "TRIP",
            G,
            "STOP",
            "OK",
            "READY",
            "BOOST_EN",
            "STOP",
            "STOP",
            V,
        ],
        "1A 1B 1Y 2A 2B 2Y GND 3Y 3A 3B 4Y 4A 4B VCC",
        "https://www.ti.com/lit/ds/symlink/sn74hc132.pdf",
    )
    cap(9, "100n 16V X7R", V)
    res(8, "470k 1%", V, "DELAY")
    cap(10, "1u 16V X7R", "DELAY")
    res(9, "10k 1%", V, "FAULT_N")
    res(10, "470k 1%", "FAULT_N", "HOLD")
    cap(11, "1u 16V X7R", V, "HOLD")
    res(11, "100k 1%", "BOOST_EN", G)
    res(12, "10k 1% 0.25W", "MID24", G, "1206_3216")
    res(13, "2.2k 1%", "DELAY", "READY")
    res(14, "2.2k 1%", "HOLD", "CLEAR_N")
    return parts


if __name__ == "__main__":
    PCB.mkdir(parents=True, exist_ok=True)
    generate(
        PCB,
        "C11",
        "power",
        build(),
        [
            (15, 12, "AFX-1000C   /   C11   /   5.1 V ONLY   /   ENGINEERING SAMPLE"),
            (15, 19, "J4 PANEL   J3 INSERT 5 V   J24 INSERT 24 V   /   VERIFY POLARITY BEFORE CONNECTION"),
        ],
        page=(520, 430),
        flags=[],
    )
    f = PCB / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    f = PCB / "bom.csv"
    f.write_text(f.read_text())
    pro = json.loads((ROOT.parent / "c10/controller/panel.kicad_pro").read_text())
    pro["meta"]["filename"] = "power.kicad_pro"
    pro["board"]["design_settings"]["rules"].update(min_clearance=0.20, min_track_width=0.20)
    pro["net_settings"]["classes"][0]["clearance"] = 0.20
    (PCB / "power.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")
