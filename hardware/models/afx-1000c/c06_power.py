"""C06 single boost/inverter pair, six independently regulated outputs."""

from shutil import copyfile

from design import HERE, NAME, schematic
from shared_reference import C04
from shared_reference import circuit as baseline

ROOT = HERE / "c06"
DS = "https://www.analog.com/media/en/technical-documentation/data-sheets/ADP5071.pdf"
# ADP5071 Rev E Table 5. TSSOP numbers differ from LFCSP.
PINS = """
PGND AGND
SW1 RAW_P_SW
INBK BOOST_IN
SYNC/FREQ AGND
SEQ ADP_REG
SLEW ADP_REG
FB1 RAW_P_FB
COMP1 COMP_P
EN1 ADP_EN
SS ADP_SS
EN2 ADP_EN
COMP2 COMP_N
FB2 RAW_N_FB
VREF ADP_REF
AGND AGND
VREG ADP_REG
PVIN1 VIN_PROTECTED
PVINSYS VIN_PROTECTED
PVIN2 VIN_PROTECTED
SW2 RAW_N_SW
EPAD AGND
"""
REMOVE = {"U13", "L3", "L6", "L7", "L8", "D3", "D4", "C1", "C14", "R46", "R47", "R50"} | {
    f"C{i}" for i in range(63, 77)
}


def circuit():
    parts = {c["ref"]: c for c in baseline() if c["ref"] not in REMOVE}
    u = parts["U1"]
    u.update(
        part="ADP5071AREZ",
        footprint="Package_SO:ETSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3x4.2mm",
        source=DS,
        note="Rev E, RE-20-1. Simultaneous enable after digital ramp. Check start, switch stress and compensation.",
    )
    u["pins"] = []
    for i, line in enumerate(PINS.strip().splitlines(), 1):
        label, net = line.split()
        kind = (
            "power_in"
            if i in (1, 15, 17, 18, 19, 21)
            else "power_out"
            if i in (3, 14, 16)
            else "passive"
            if i in (2, 8, 10, 12, 20)
            else "input"
        )
        u["pins"].append(dict(number=str(i), name=label, kind=kind, side="L" if i <= 10 else "R", net=net))

    def pair(ref, a, b, value=None, fp=None, note=""):
        c = parts[ref]
        assert len(c["pins"]) == 2
        for p, n in zip(c["pins"], (a, b), strict=True):
            p["net"] = n
        if value:
            c.update(part=value, source=DS, note=note)
        if fp:
            c["footprint"] = fp

    pair("L1", "BOOST_IN", "RAW_P_SW")
    pair("L2", "RAW_N_SW", "AGND", parts["L1"]["part"], parts["L1"]["footprint"])
    parts["L2"]["source"] = parts["L1"]["source"]
    pair("D2", "RAW_N_SW", "RAW_N22")
    for r, n, m, v in [
        ("R1", "RAW_P22", "RAW_P_FB", "267k"),
        ("R3", "RAW_P_FB", "AGND", "10k"),
        ("R4", "ADP_REF", "RAW_N_FB", "10k"),
        ("R5", "RAW_N_FB", "RAW_N22", "280k"),
    ]:
        pair(r, n, m, v + " 0.1% 10ppm", note="Allocate 0.25% total per resistor.")
    pair("C11", "ADP_REF", "AGND", "1uF 16V X7R")
    pair("C12", "ADP_REG", "AGND", "1uF 16V X7R")
    pair("R6", "COMP_P", "ZERO_P", "4.99k 1%")
    pair("C13", "ZERO_P", "AGND", "68nF 16V X7R")
    pair("R7", "COMP_N", "ZERO_N", "10k 1%")
    pair("C15", "ZERO_N", "AGND", "47nF 16V X7R")
    pair("R49", "ADP_SS", "AGND", "51.1k 1%")
    # Enable both together at ~4.45 V. Gate lacks any load qualification role.
    pair("R44", "5V_DIG_SRC", "ADP_EN", "28.7k 0.1%")
    pair("R45", "ADP_EN", "AGND", "10k 0.1%")
    # Drop part of the low-rail heat into two distributed power resistors.
    for ref, s in [("R8", "P"), ("R9", "N")]:
        from copy import deepcopy

        assert ref not in parts
        c = parts[ref] = deepcopy(parts["R45"])
        c.update(ref=ref, x=381.0 if s == "P" else 533.4, y=1206.5)
        pair(
            ref,
            "RAW_" + s + "22",
            "RAW_" + s + "17",
            "33R 1% 2W",
            "Resistor_SMD:R_2512_6332Metric",
            "Check derating, inrush and single-fault energy. RAW_*17 varies with load.",
        )
        c["source"] = ""
    return list(parts.values())


def generate():
    parts = circuit()
    schematic(parts, ROOT, "C06")
    table = ROOT / "fp-lib-table"
    table.write_text(
        table.read_text().replace("${KIPRJMOD}/RMX_C01.pretty", "${KIPRJMOD}/../power/RMX_C01.pretty")
    )
    copyfile(C04 / (NAME + ".kicad_dru"), ROOT / (NAME + ".kicad_dru"))


if __name__ == "__main__":
    generate()
