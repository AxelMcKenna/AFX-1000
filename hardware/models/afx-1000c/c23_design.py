"""C23 uses C22 copper and changes exactly three populated resistors."""

import shutil

import c22_design as prior
from c17_design import write
from verify_c10 import rows

from hardware.electronics.common.flat_schematic import generate

ROOT = prior.ROOT.parent / "c23"
POWER = ROOT / "power"
VALUES = {
    "R5": ("54.9k 1%", "U2 current limit. Verify total error within 1.5% including drift."),
    "R10": ("100k 1%", "Same 0805 as R11. Timing resistor. Verify within 1.5% including drift."),
    "R15": ("1.30k 0.1%", "U1 only. 2.565 A nominal. Verify within 0.2% including drift."),
}


def contract():
    parts = prior.contract()
    for p in parts:
        if p["ref"] in VALUES:
            p["part"], p["note"] = VALUES[p["ref"]]
    return parts


def board():
    pcb = (prior.POWER / "power.kicad_pcb").read_text()
    assert pcb.count("C22 POWER") == 1
    old = {p["ref"]: p["part"] for p in prior.contract()}
    for ref, (value, _) in VALUES.items():
        pattern = f'(property "Value" "{old[ref]}"'
        assert pcb.count(pattern) == 1
        pcb = pcb.replace(pattern, f'(property "Value" "{value}"')
    return pcb.replace("C22 POWER", "C23 POWER")


def materials(save=False):
    def item(path, data):
        if save:
            path.write_text(data)
        assert path.read_text() == data, path

    item(POWER / "power.kicad_pcb", board())
    for name in ("cost-check.json", "quote.py", "tones.py", "wires.csv", "wiring.html"):
        item(ROOT / name, (prior.ROOT / name).read_text().replace("C22 ", "C23 "))
    for name in ("orders.csv", "quote.csv"):
        entries = rows(prior.ROOT / name)
        for row in entries:
            field = "order" if name == "orders.csv" else "include"
            row[field] = row[field].replace("C22 ", "C23 ")
            if "W.R15" in row.get("placements", "").split():
                assert {"W.R5", "W.R10", "W.R11"} <= set(row["placements"].split())
                row[field] = row[field].replace("75k,", "54.9k, two 100k,").replace("1.43k", "1.30k")
                assert "54.9k" in row[field] and "1.30k" in row[field]
            if row["group"] == "Power" and field == "include":
                row[field] += " Confirm R5 54.9k, R10 100k and R15 1.30k. Verify drift limits per W BOM."
        if save:
            write(ROOT / name, entries)
        assert rows(ROOT / name) == entries
    return {k: v for k, (v, _) in VALUES.items()}


if __name__ == "__main__":
    POWER.mkdir(parents=True, exist_ok=True)
    shutil.copytree(prior.POWER / "RMX_C12.pretty", POWER / "RMX_C12.pretty", dirs_exist_ok=True)
    shutil.copy(prior.POWER / "power.kicad_pro", POWER)
    generate(
        POWER,
        "C23W",
        "power",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C23 POWER / REVIEW / 5.1 V SEALED SUPPLY ONLY"),
            (20.32, 25.4, "W.J4 DIRECT TAILS / NO HEADER / J3 FOR INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 FORCED PWM / R5 54.9k / R10 100k / R15 1.30k"),
        ],
        page=(550, 680),
        flags=[],
    )
    for filename in ("fp-lib-table", "bom.csv"):
        path = POWER / filename
        path.write_text(path.read_text().replace("KICAD10_", "KICAD9_"))
    materials(True)
