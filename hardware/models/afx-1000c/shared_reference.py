"""AFX-1000C C04. Keep the independent load window reference and all six outputs."""

import shutil

from design import HERE, NAME, OUT, design, schematic

C04 = HERE / "c04"
REMOVED = {"U4", "C30", "C31", "U12", "R18", "R21", "R26"}
# The new ratios allow a total 1000 ppm per element including aging, assembly
# and self-heating. R200/R201 retain their selected digital feedback parts.
RATIOS = {
    "R17": "10k",
    "R19": "1k",
    "R20": "560k",
    "R22": "200k",
    "R25": "280k",
    "R27": "200k",
    "R34": "576k",
    "R35": "1.6k",
    "R36": "150k",
    "R39": "360k",
    "R40": "4.75k",
    "R41": "150k",
}


def circuit():
    parts = [c for c in design() if c["ref"] not in REMOVED]
    byref = {c["ref"]: c for c in parts}

    def connect(ref, number, net):
        pin = next(p for p in byref[ref]["pins"] if p["number"] == str(number))
        pin["net"] = net

    for ref in ("R17", "R19"):
        connect(ref, 1, "P03_REF5")
    for ref, net in [("R20", "P19_FB"), ("R25", "P12_FB")]:
        connect(ref, 2, net)
    for pin in (3, 5):
        connect("U6", pin, "AGND")
    for ref in ("R36", "R41"):
        connect(ref, 2, "INV_REF")
    for ref in ("C33", "R19"):
        connect(ref, 1 if ref == "C33" else 2, "INV_REF")
    byref["U6"]["note"] = (
        "Inverting SET servos referenced to AGND. Check off-state injection and positive-rail input common mode."
    )
    byref["U21"]["note"] = (
        "Shared source reference. Retain separate filters for U24, U5 and U6. Window reference U506 remains independent."
    )
    for r, c in byref.items():
        if r in RATIOS or (r.startswith("R") and c["part"].endswith(" 0.01% 5ppm")):
            value = RATIOS.get(r, c["part"].split()[0])
            c["part"] = value + " 0.05% 5ppm"
            c["note"] = (
                "Require <=1000 ppm total per element, including temperature, drift, mounting and aging."
            )
    return parts


if __name__ == "__main__":
    schematic(circuit(), C04, "C04")
    shutil.copyfile(OUT / (NAME + ".kicad_dru"), C04 / (NAME + ".kicad_dru"))
    table = C04 / "fp-lib-table"
    table.write_text(
        table.read_text().replace("${KIPRJMOD}/RMX_C01.pretty", "${KIPRJMOD}/../power/RMX_C01.pretty")
    )
