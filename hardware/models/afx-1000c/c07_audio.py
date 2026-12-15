"""Generate C07's standalone insert board using the B1 dry path and watchdog."""

import json
from copy import deepcopy
from pathlib import Path

from hardware.electronics.common.flat_schematic import generate

BASE = Path(__file__).resolve().parent / "c07"
OUT = BASE / "audio"


def build():
    p = json.loads((BASE / "b1-core.json").read_text())

    def add(ref, value, fp, nets, names=None, types=None, source=""):
        nets = nets.split()
        pins = [
            dict(
                number=str(i + 1),
                net=None if n == "-" else n,
                name=names[i] if names else str(i + 1),
                kind=types[i] if types else "passive",
            )
            for i, n in enumerate(nets)
        ]
        p[ref] = dict(ref=ref, part=value, footprint=fp, pins=pins, source=source, note="")

    def copy(ref, src, nets, val=None):
        part = deepcopy(p[src])
        part["ref"] = ref
        if val:
            part.update(part=val, source="")
        for pin, n in zip(part["pins"], nets.split(), strict=True):
            pin["net"] = n if n != "-" else None
        p[ref] = part

    def hdr(ref, val, nets):
        add(
            ref, val, "Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical" % len(nets.split()), nets
        )

    def res(ref, v, a, b):
        add(ref, v, "Resistor_SMD:R_0603_1608Metric", a + " " + b)

    def bulk(ref, v, a, b):
        add(ref, v, "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", a + " " + b)

    # Split power upstream of F1. Only the audio carrier and coils draw through it.
    hdr("J_PWR1", "5V carrier branch", "VIN5 GND")
    copy("F1", "F1", "VIN5 +5V")
    hdr("J_BP2", "Seed D13 D26 D28 D9 3V3D GND", "HEARTBEAT DSP_READY RELAY_PERMISSION SEND +3V3 GND")
    hdr("J24", "24V filtered branch", "VIN24 GND")
    add("D24", "SS16", "Diode_SMD:D_SMA", "A24 VIN24", ["K", "A"])
    bulk("C54", "47uF 35V", "A24", "GND")
    res("R51", "2.2k 0.1%", "A24", "VMID")
    res("R52", "2.2k 0.1%", "VMID", "GND")
    bulk("C51", "100uF 25V", "VMID", "GND")
    copy("C52", "C400", "VMID GND")
    # Open-drain with existing hardware health. Sense actual midpoint.
    res("R53", "255k 0.1%", "VMID", "V24_SENSE")
    res("R54", "10k 0.1%", "V24_SENSE", "GND")
    copy("U33", "U32", "EXT_RAILS_OK GND +3V3 - V24_SENSE +3V3", "TPS3808G01DBVR")
    copy("C53", "C400", "+3V3 GND")

    def dual(ref, value, rail, bias, out, fb):
        add(
            ref,
            value,
            "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
            f"{out}_L {fb}_L {bias} GND {bias} {fb}_R {out}_R {rail}",
            "OUTA INA- INA+ V- INB+ INB- OUTB V+".split(),
            "output input input power_in input input output power_in".split(),
            "https://www.ti.com/lit/ds/symlink/" + value[:7].lower() + ".pdf",
        )

    dual("U28", "TLV9062IDR", "+5V", "VREF_2V5", "BUF", "PAD")
    dual("U29", "OPA1656IDR", "A24", "VMID", "LINE", "FB")
    copy("C401", "C400", "A24 GND", "100nF 50V X7R")
    # Feedback is never open. NC parallels the input-stage feedback resistor in master mode.
    for ref, n in [
        ("K2", "+5V IP_L PAD_L - - PAD_R IP_R GAIN_LOW"),
        ("K3", "+5V - FB_L OP_L OP_R FB_R - GAIN_LOW"),
    ]:
        add(
            ref,
            "G6K-2F-Y DC5",
            "Relay_SMD:Relay_DPDT_Omron_G6K-2F-Y",
            n,
            "COIL+ NC1 COM1 NO1 NO2 COM2 NC2 COIL-".split(),
        )
    res("R55", "100 1%", "SEND", "GATE")
    res("R56", "47k 1%", "GATE", "GND")
    copy("Q2", "Q1", "GATE GND GAIN_LOW")
    add("D2", "SS16", "Diode_SMD:D_SMA", "+5V GAIN_LOW", ["K", "A"])
    for i, side in [(410, "L"), (430, "R")]:

        def pair(prefix, k, v, x, y):
            copy(prefix + str(i + k), prefix + str(i + k), f"{x}_{side} {y}_{side}", v)

        # AC coupling into virtual earth on both paths. Two inversions preserve polarity.
        pair("R", 0, "22.1k 0.1%", "INPUT_AC", "PAD")
        pair("R", 1, "6.19k 0.1%", "BUF", "PAD")
        res("R" + str(i + 9), "6.19k 0.1%", "BUF_" + side, "IP_" + side)
        pair("C", 1, "100pF C0G 50V", "BUF", "PAD")
        # 47uF positive terminal faces VMID through the 4.99k input.
        bulk("C" + str(i + 3), "47uF 35V", "AMP_" + side, "DAC_" + side)
        pair("R", 5, "4.99k 0.1%", "AMP", "FB")
        pair("R", 6, "35.7k 0.1%", "LINE", "FB")
        res("R" + str(i + 4), "35.7k 0.1%", "LINE_" + side, "OP_" + side)
        copy("C" + str(i + 5), "C411", f"LINE_{side} FB_{side}", "15pF C0G 50V")
        pair("R", 7, "100 1%", "LINE", "LINE_ISOLATED")
        bulk("C" + str(i + 4), "47uF 35V", "LINE_ISOLATED_" + side, "WET_" + side)
    for i, c in enumerate(p.values()):
        c.update(x=round(76.2 + 139.7 * (i % 7), 4), y=round(76.2 + 76.2 * (i // 7), 4))
        for j, pin in enumerate(c["pins"]):
            pin["side"] = "L" if j * 2 < len(c["pins"]) else "R"
    return list(p.values())


def main():
    components = build()
    generate(
        OUT,
        "C07",
        "insert",
        components,
        [(24, 23, "AFX-1000C C07  /  Dual range insert, independent bypass. Engineering only.")],
        page=(1020, 1570),
        flags=[(v, 76.2 + 127 * i, 1524) for i, v in enumerate(["GND", "+5V", "+3V3", "A24"])],
    )
    for name in ["bom.csv", "fp-lib-table"]:
        f = OUT / name
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))


if __name__ == "__main__":
    main()
