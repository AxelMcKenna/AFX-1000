"""C25 clocked boost supervision. The PCB remains the routing master."""

import shutil

import c24_design as previous

from hardware.electronics.common.flat_schematic import generate

ROOT = previous.ROOT.parent / "c25"
POWER = ROOT / "power"
TIMER = "https://www.analog.com/media/en/technical-documentation/data-sheets/699412fb.pdf"
LOGIC = "https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf"
RESET = "https://www.ti.com/lit/ds/symlink/tps3808.pdf"


def contract():
    parts = {p["ref"]: p for p in previous.contract()}

    def change(ref, value, nets, note, source=""):
        p = parts[ref]
        p.update(part=value, note=note, source=source)
        for pin, net in zip(p["pins"], nets.split(), strict=True):
            pin["net"] = net

    change("R8", "100k 1%", "STAR5 READY", "Pull up U7 open drain. Check both READY inputs.")
    change("R13", "100k 1%", "STAR5 CT", "CT to supply through 40k to 200k for 180 to 420 ms reset.")
    change("R14", "93.1k 0.1%", "STAR5 UV", "U7 upper leg. Include drift within 0.2%.")
    parts["R21"] = dict(
        parts["R20"], ref="R21", x=259.08, y=754.38, pins=[dict(pin) for pin in parts["R20"]["pins"]]
    )
    change("R21", "10k 0.1%", "UV GND", "U7 lower leg. Include drift within 0.2%.")
    change("R10", "130k 1%", "TSET GND", "U5 timing. Include drift within 1.5%. Clean SET node.")
    change("R19", "100k 1%", "STAR5 DIV", "Code 6 top. Include drift within 1.5%.", parts["R19"]["source"])
    change("R20", "68.1k 1%", "DIV GND", "Code 6 bottom. Include drift within 1.5%.")
    for ref, ic in (("C10", "U7"), ("C11", "U6"), ("C19", "U5")):
        change(ref, "100nF X7R 25V", "STAR5 GND", ic + " bypass.")

    def ic(ref, value, names, nets, source, note, x, y):
        pins = [
            dict(number=str(i), name=name, net=net, kind="passive", side="L" if i <= 3 else "R")
            for i, (name, net) in enumerate(zip(names.split(), nets.split(), strict=True), 1)
        ]
        parts[ref] = dict(
            ref=ref,
            part=value,
            pins=pins,
            source=source,
            note=note,
            x=x,
            y=y,
            footprint="Package_TO_SOT_SMD:" + ("T" if ref == "U5" else "") + "SOT-23-6",
        )

    ic(
        "U5",
        "LTC6994IS6-1#TRMPBF",
        "IN GND SET DIV V+ OUT",
        "BOOST_EN GND TSET DIV STAR5 ARMED",
        TIMER,
        "LTFCV. Rising edge delay only. Never substitute the -2.",
        55.88,
        703.58,
    )
    ic(
        "U6",
        "SN74LVC1G97DBVR",
        "B GND A Y VCC C",
        "STAR5 GND FAULT_N CLEAR_N STAR5 ARMED",
        LOGIC,
        "B tied high. C selects A when armed. Schmitt inputs.",
        55.88,
        754.38,
    )
    ic(
        "U7",
        "TPS3808G01DBVR",
        "RESET_N GND MR_N CT SENSE VDD",
        "READY GND STAR5 CT UV STAR5",
        RESET,
        "G01 adjustable. MR tied high. RESET_N inhibits U3.",
        157.48,
        754.38,
    )
    return list(parts.values())


if __name__ == "__main__":
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(previous.POWER / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(previous.POWER / "power.kicad_pro", POWER)
    generate(
        POWER,
        "C25W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C25 POWER / REVIEW / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 FORCED PWM / R5 54.9k / R10 130k / R15 1.30k"),
            (20.32, 675.64, "U5 CODE 6 / U6 CLEAR_N = !ARMED OR FAULT_N / U7 ADJUSTABLE RESET"),
        ],
        page=(550, 810),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))
