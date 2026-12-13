"""AFX-1000C C02. Run from this directory with repo root on PYTHONPATH."""

import csv
import json
from pathlib import Path

from grades import grades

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
    # The two raw dividers keep the original nominal 21:1 and 14:1 ratios.
    parts = [c for c in parts if c["ref"] not in {"R2", "R48"}]
    by_ref = {c["ref"]: c for c in parts}
    for r, end in [("R1", "RAW_P_FB"), ("R47", "RAW_N17")]:
        by_ref[r]["part"] = "210k 0.05% 5ppm"
        by_ref[r]["pins"][1]["net"] = end
    by_ref["R3"]["part"] = "10k 0.05% 5ppm"
    inlet = by_ref["J101"]
    inlet.update(
        part="JST B2P-VH (VHR-2N/SVH-41T-P1.1 AWG16)",
        footprint="Connector_JST:JST_VH_B2P-VH_1x02_P3.96mm_Vertical",
        note="Vertical 12 V inlet by Q101. Check mating height, harness bend and lid clearance.",
    )
    # TI OPAx192 D packages, top view, section 5. U24 still starts from
    # protected VIN before the buck and the delayed positive raw rail.
    dual = by_ref["U5"]
    dual.update(
        part="OPA2192IDR",
        footprint=by_ref["U6"]["footprint"],
        source=by_ref["U6"]["source"],
        note="Dedicated positive pair. No parked channels.",
    )
    original = {pin["number"]: pin for pin in dual["pins"]}
    dual["pins"] = [
        dict(original[old], number=str(num))
        for num, old in enumerate(("1", "2", "3", "11", "5", "6", "7", "4"), 1)
    ]
    by_ref["U6"]["part"] = "OPA2192IDR"
    single = by_ref["U24"]
    single.update(part="OPA192IDR", source="https://www.ti.com/lit/ds/symlink/opa192.pdf")
    original = {pin["number"]: pin for pin in single["pins"]}
    single["pins"] = [
        dict(original[old], number=new)
        for old, new in (("1", "6"), ("2", "2"), ("3", "3"), ("4", "4"), ("8", "7"))
    ]
    for i in ("1", "5", "8"):
        single["pins"].append(dict(number=i, name="NC", kind="passive", side="R", net=None))
    # All local monitor nets get their own namespace. In particular, the two
    # negative feedback loops in the source must never see the monitor op-amps.
    table = grades(json.loads((MONITOR / "monitor-map.json").read_text()))
    for i, c in enumerate(json.loads((MONITOR / "components.json").read_text())):
        grade = table.get(c["ref"], "0.05% 5ppm")
        c["ref"] = monitor_ref(c["ref"])
        if c["ref"] == "U505":
            c["part"] = "OPA4192IDR"
        c["x"] = round(76.2 + 152.4 * (i % 8), 4)
        c["y"] = round(3556 + 76.2 * (i // 8), 4)
        if "0.01% 5ppm" in c["part"]:
            c["part"] = c["part"].replace("0.01% 5ppm", grade)
            c["note"] = (
                "C02 monitor. See grades.py for the total allocation including drift, aging and assembly."
            )
        for pin in c["pins"]:
            if pin["net"] not in RETURN:
                pin["net"] = "MON_" + pin["net"]
        parts.append(c)
    for c in parts:
        if c["ref"] in ("C32", "C33", "U10", "U11") or c["footprint"].startswith("RMX_E13:"):
            c["footprint"] = "RMX_C01:" + c["footprint"].split(":")[1]
    return parts


def schematic(parts, out=OUT, revision="C02"):
    out.mkdir(exist_ok=True)
    flags = "DC_IN AGND VIN_IC 5V_DIG_SRC P03_PRE6V RAW_P22 RAW_N22 RAW_P17 RAW_N17 NREF_2V5 V5_REG V3V3_IO".split()
    if revision in ("C04", "C06"):
        flags.remove("NREF_2V5")
    generate(
        out,
        "C01",
        NAME,
        parts,
        [
            (30, 30, f"AFX-1000C / {revision}   12 V input, 6 source rails. DO NOT BUILD OR POWER."),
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
    f = out / "bom.csv"
    rows = list(csv.reader(f.read_text().splitlines()))
    with f.open("w") as stream:
        csv.writer(stream, lineterminator="\n").writerows(r for r in rows if r[0] != "J103")
    for file in [out / (NAME + ".kicad_sch"), out / "RMX_C01.kicad_sym"]:
        lines = file.read_text().splitlines()
        for i, line in enumerate(lines):
            if 'C01_J103"' in line:
                lines[i] = line.replace("(in_bom yes)", "(in_bom no)")
        file.write_text(
            "\n".join(lines).replace("Standalone RMX - afx1000c", "AFX-1000C / power and rail qualification")
            + "\n"
        )
    f = out / "fp-lib-table"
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
    (out / (NAME + ".kicad_pro")).write_text(json.dumps(settings, indent=2) + "\n")


if __name__ == "__main__":
    schematic(design())
