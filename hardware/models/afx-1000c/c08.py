"""C08 reuses the C07 net definitions and makes the home insert changes explicit."""

from copy import deepcopy
from pathlib import Path

from c07_audio import build as insert
from c07_tile import build as panel

from hardware.electronics.common.flat_schematic import generate

ROOT = Path(__file__).resolve().parent / "c08"


def audio():
    p = {x["ref"]: x for x in insert()}

    def setpart(ref, value, *nets, template=None):
        if template:
            p[ref] = deepcopy(p[template])
            p[ref]["ref"] = ref
        c = p[ref]
        c.update(part=value, source="", note="")
        if nets:
            for pin, net in zip(c["pins"], nets, strict=True):
                pin["net"] = net

    # A broken enable loop holds both MR inputs low, including with internal pullups.
    setpart("J_BYP1", "CLOSE FOR PROCESS", "MANUAL_N", "+3V3")
    setpart("R26", "4.7k 1%", "MANUAL_N", "GND")
    # Monitor 5 V independently of the biased audio reference. 4.455 V nominal trip.
    setpart("U26", "TPS3808G01DBVR", "PG_OK", "GND", "MANUAL_N", "CT_5V", "SENSE5", "+3V3")
    setpart("R57", "100k 0.1%", "+5V", "SENSE5", template="R53")
    setpart("R58", "10k 0.1%", "SENSE5", "GND", template="R54")
    setpart("R500", "9.1k 0.1%")
    for ref in ("R51", "R52"):
        setpart(ref, "4.7k 0.1%")
    setpart("R53", "240k 0.1%")
    # Drain output charge while dry. Recover a little output margin for the extra load.
    for i in (410, 430):
        setpart(f"R{i + 8}", "10k 1%")
        for offset in (4, 6):
            setpart(f"R{i + offset}", "36.5k 0.1%")
    for i, c in enumerate(p.values()):
        c.update(x=round(76.2 + 139.7 * (i % 7), 4), y=round(76.2 + 76.2 * (i // 7), 4))
    return list(p.values())


if __name__ == "__main__":
    for directory, rev, name, parts, title, page, flags in [
        (
            "audio",
            "C08",
            "insert",
            audio(),
            "Isolated RCA jacks. J24 for boost output only. J_BYP1 closes for process.",
            (1020, 1570),
            [(v, 76.2 + 127 * i, 1524) for i, v in enumerate(["GND", "+5V", "+3V3", "A24"])],
        ),
        (
            "tile",
            "C08T",
            "tile",
            panel(),
            "T0 to T3. Leave U2 off T3. Set A0 and A1 in harness.",
            (450, 525),
            [(v, 76.2 + 127 * i, 505.46) for i, v in enumerate(["GND", "+3V3", "+5V"])],
        ),
    ]:
        dest = ROOT / directory
        generate(
            dest, rev, name, parts, [(25.4, 17.78, "AFX-1000C C08  /  " + title)], page=page, flags=flags
        )
        for f in (dest / "bom.csv", dest / "fp-lib-table"):
            f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
