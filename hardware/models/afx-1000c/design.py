"""AFX-1000C C01. Run from this directory with repo root on PYTHONPATH."""

import csv
import json
from pathlib import Path

from hardware.electronics.common.flat_schematic import generate

HERE = Path(__file__).resolve().parent
HW = HERE.parents[1]
SOURCE = HW / "electronics/power_distribution/p03"
MONITOR = HW / "electronics/rail_monitor"
OUT = HERE / "power"
NAME = "afx1000c"
# Independent external load sense is intentional. Never sense before the guard.
RETURN = {
    "AGND",
    "V3V3_IO",
    "P19",
    "N19",
    "P12",
    "N12",
    "V5_REG",
    "5V_DIG",
    "NBIAS_L",
    "NBIAS_R",
    "PRE_ANALOG_OK",
    None,
}


def monitor_ref(ref):
    return ref[0] + str(500 + int(ref[1:]))


def design():
    parts = json.loads((SOURCE / "components.json").read_text())
    for c in parts:
        if c["ref"] in {"R1", "R2", "R3", "R4", "R5", "R44", "R45", "R46", "R47", "R48"}:
            c["part"] = c["part"].split()[0] + " 0.05% 5ppm"
            c["note"] = "Raw converter divider. Require <=0.1% total per element. Recheck ripple and duty."
    # All local monitor nets get their own namespace. In particular, the two
    # negative feedback loops in the source must never see the monitor op-amps.
    for i, c in enumerate(json.loads((MONITOR / "components.json").read_text())):
        c["ref"] = monitor_ref(c["ref"])
        c["x"] = round(76.2 + 152.4 * (i % 8), 4)
        c["y"] = round(3556 + 76.2 * (i // 8), 4)
        if "0.01% 5ppm" in c["part"]:
            c["part"] = c["part"].replace("0.01% 5ppm", "0.05% 5ppm")
            c["note"] = "C01 monitor. Require <=0.1% total including drift, aging and assembly."
        for pin in c["pins"]:
            if pin["net"] not in RETURN:
                pin["net"] = "MON_" + pin["net"]
        parts.append(c)
    for c in parts:
        if c["ref"] in ("C32", "C33", "U10", "U11") or c["footprint"].startswith("RMX_E13:"):
            c["footprint"] = "RMX_C01:" + c["footprint"].split(":")[1]
    return parts


def schematic(parts):
    OUT.mkdir(exist_ok=True)
    flags = "DC_IN AGND VIN_IC 5V_DIG_SRC P03_PRE6V RAW_P22 RAW_N22 RAW_P17 RAW_N17 NREF_2V5 V5_REG V3V3_IO".split()
    generate(
        OUT,
        "C01",
        NAME,
        parts,
        [
            (30, 30, "AFX-1000C / C01   12 V input, 6 source rails. DO NOT BUILD OR POWER."),
            (
                30,
                3480,
                "J2/J3 are source side. J501/J502 are protected sense. External shutdown and startup interlock required.",
            ),
            (
                30,
                3495,
                "Load windows / J503 bias sense / J504 PRE_ANALOG_OK. Keep the dry path until qualified.",
            ),
        ],
        page=(1300, 5400),
        flags=[(n, round(38.1 + i * 76.2, 4), 3429) for i, n in enumerate(flags)],
    )
    # The shared generator writes CRLF. Keep diffs clean and mark the probe as bare copper.
    f = OUT / "bom.csv"
    rows = list(csv.reader(f.read_text().splitlines()))
    with f.open("w") as stream:
        csv.writer(stream, lineterminator="\n").writerows(r for r in rows if r[0] != "J103")
    for file in [OUT / (NAME + ".kicad_sch"), OUT / "RMX_C01.kicad_sym"]:
        lines = file.read_text().splitlines()
        for i, line in enumerate(lines):
            if 'C01_J103"' in line:
                lines[i] = line.replace("(in_bom yes)", "(in_bom no)")
        file.write_text(
            "\n".join(lines).replace("Standalone RMX - afx1000c", "AFX-1000C / power and rail qualification")
            + "\n"
        )
    f = OUT / "fp-lib-table"
    f.write_text(
        f.read_text()
        .replace(
            "${KIPRJMOD}/RMX_P03.pretty",
            "${KIPRJMOD}/../../../electronics/power_distribution/p03/RMX_P03.pretty",
        )
        .replace("${KIPRJMOD}/RMX_E13.pretty", "${KIPRJMOD}/../../../electronics/rail_monitor/RMX_E13.pretty")
    )
    settings = json.loads((SOURCE / "power_p03.kicad_pro").read_text())
    settings["meta"]["filename"] = NAME + ".kicad_pro"
    (OUT / (NAME + ".kicad_pro")).write_text(json.dumps(settings, indent=2) + "\n")


if __name__ == "__main__":
    schematic(design())
