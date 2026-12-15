"""Generate the C14 assembly variant directly from the C12 and C13 board masters."""

import csv
import json
import re
import shutil
import subprocess
from copy import deepcopy
from pathlib import Path

import c12_costs
import c12_design
import c13_design
from c11_costs import FX, TAX, D, cents, totals

from hardware.electronics.common.flat_schematic import generate

ROOT = Path(__file__).resolve().parent / "c14"
BOARDS = {"power": c12_design.ROOT / "power", "insert": c13_design.AUDIO}
CAP = "35ZLH100MEFC6.3X11"
CAP_URL = "https://www.rubycon.co.jp/wp-content/uploads/catalog-aluminum/ZLH.pdf"
RESISTORS = {"R6": "CRCW25128R20FKEGHP", "R7": "CRCW25126R80FKEGHP"}
VALUES = {
    "power": {"R6": "8.2R 1% 1.5W HP", "R7": "6.8R 1% 1.5W HP", "R10": "75k 1%", "C11": "4.7u 16V X7R"},
    "insert": {"C54": "100uF 35V", "R53": "604k 0.1%"},
}


def contract(name):
    parts = c13_design.audio() if name == "insert" else c12_design.contract("power")
    for p in parts:
        ref = p["ref"]
        if ref not in VALUES[name]:
            continue
        p["part"] = VALUES[name][ref]
        if ref == "C54":
            p.update(
                source=CAP_URL, note=f"Rubycon {CAP}. Positive pad 1 to A24. Check 6.8 x 12.5 mm envelope."
            )
        elif ref in RESISTORS:
            p.update(note=RESISTORS[ref] + ". Verify single and repetitive pulses on actual copper.")
        elif ref == "C11":
            p.update(note="Qualify effective 3.8 to 5.17 uF across timing swing, temperature and ageing.")
    if name == "insert":
        tap = deepcopy(next(p for p in parts if p["ref"] == "R53"))
        tap.update(
            ref="R59",
            part="845k 0.1%",
            x=914.4,
            y=1219.2,
            note="A24 contribution to U33. Fit with R53 = 604k.",
        )
        tap["pins"][0]["net"] = "A24"
        parts.append(tap)
    return parts


def board(name):
    src = BOARDS[name]
    dest = ROOT / src.name
    dest.mkdir(exist_ok=True, parents=True)
    parts = contract(name)
    for lib in src.glob("*.pretty"):
        shutil.copytree(lib, dest / lib.name, dirs_exist_ok=True)
    shutil.copy(src / (name + ".kicad_pro"), dest)
    path = src / (name + ".kicad_pcb")
    pcb = path.read_text()
    for ref, value in VALUES[name].items():
        pattern = rf'(\(property "Reference" "{ref}".*?\(property "Value" ")[^"]+"'
        pcb, count = re.subn(pattern, rf'\g<1>{value}"', pcb, flags=re.S)
        assert count == 1
    legend = "C12 POWER" if name == "power" else "AFX-1000C  /  C13"
    assert pcb.count(legend) == 1
    (dest / path.name).write_text(pcb.replace(legend, re.sub("C1[23]", "C14", legend)))
    insert = name == "insert"
    if insert:
        subprocess.run(["/usr/bin/python3", ROOT.parent / "c14_route.py", dest / path.name], check=True)
    generate(
        dest,
        "C14A" if insert else "C14W",
        name,
        parts,
        [
            (
                20.32,
                17.78,
                f"AFX-1000C C14 / {name.upper()} / C14 POWER AND INSERT WITH C12 PANEL / REVIEW ONLY",
            ),
            (
                20.32,
                25.4,
                "C54 100u 35V / D24 BAND TO A24"
                if insert
                else "5.1 V ONLY / R6 8.2R AND R7 6.8R / R10 75k AND C11 4.7u",
            ),
        ],
        page=(1020, 1570) if insert else (520, 497),
        flags=[(v, 76.2 + 127 * i, 1524) for i, v in enumerate(["GND", "+5V", "+3V3", "A24"])]
        if insert
        else [],
    )
    for f in (dest / "fp-lib-table", dest / "bom.csv"):
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))


def lots(owner=True):
    rows = c12_costs.lots(owner)
    for r in rows:
        refs = r["placements"].split()
        if "A.R53" in refs:
            r["placements"] += " A.R59"
            r["order"] += " and U33 divider (604k, 845k, 10k, all 0.1%)"
        if r["order"].startswith("C12 94"):
            r["order"] = r["order"].replace("C12", "C14")
        if "A.D24" in refs:
            r["order"] = "F1, TVS, FETs, D24 STPS2L40AF and other Schottkys"
        if "W.R6" in refs:
            r["order"] = (
                "Power resistor and ceramic lots including "
                + ", ".join(RESISTORS.values())
                + ", 75k, screened 4.7u, 8.2 nF C0G, 1.43k 0.1% and B340A-13-F"
            )
        if "A.C54" in refs:
            refs.remove("A.C54")
            r["placements"] = " ".join(refs)
            assert r["paid_qty"] == 5 and len(refs) == 4
    unit = D("0.40")
    rows.append(
        dict(
            group="Audio",
            order="Rubycon " + CAP,
            paid_qty=1,
            currency="USD",
            unit=unit,
            basis="allowance",
            nzd_incl_gst=cents(unit * FX * TAX),
            source="",
            placements="A.C54",
        )
    )
    expected = [
        f"{code}.{p['ref']}"
        for code, parts in (
            ("P", c12_design.contract("panel")),
            ("A", contract("insert")),
            ("W", contract("power")),
        )
        for p in parts
    ]
    assert sorted(expected) == sorted(ref for row in rows for ref in row["placements"].split())
    return rows


def summary():
    a, b = (json.loads(totals(lots(owner))) for owner in (True, False))
    return {**a, "all_163_factory_nzd": b["total"], "all_163_factory_allowances": b["allowances"]}


def write_csv(name, rows):
    with (ROOT / name).open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    for name in BOARDS:
        board(name)
    write_csv("orders.csv", lots())
    info = summary()
    (ROOT / "cost-check.json").write_text(json.dumps(info, indent=2) + "\n")
    shutil.copy(c13_design.ROOT / "quote.py", ROOT)
    with (c13_design.ROOT / "quote.csv").open() as f:
        template = list(csv.DictReader(f))
    for r in template:
        r["estimated_nzd"] = f"{info['by_group'][r['group']]:.2f}"
        r["include"] = (
            r["include"]
            .replace("111", "112")
            .replace("C13 insert parts with STPS2L40AF", "C14 insert parts with R59, STPS2L40AF and " + CAP)
            .replace(
                "new carrier parts", "C14 power parts including both HP resistor values and screened C11"
            )
        )
    write_csv("quote.csv", template)
