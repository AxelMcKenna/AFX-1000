"""C15 adds a local supervisor timer to the C14 insert. Regenerate from the C14 master."""

import csv
import json
import shutil
import subprocess
from copy import deepcopy

import c14_design as old
from c11_costs import FX, TAX, D, cents, totals

from hardware.electronics.common.flat_schematic import generate

ROOT = old.ROOT.parent / "c15"
AUDIO = ROOT / "audio"
VALUE = "1.5uF 25V X7R 10%"
CT_PART = "C2012X7R1E155KT000N"
CT_URL = "https://www.lcsc.com/product-detail/C338028.html"
SOURCE = "https://www.ti.com/lit/ds/symlink/tps3808.pdf"


def audio():
    parts = old.contract("insert")
    keyed = {p["ref"]: p for p in parts}
    monitor = keyed["U33"]
    assert monitor["pins"][3]["name"] == "CT" and monitor["pins"][3]["net"] is None
    monitor["pins"][3]["net"] = "CT_LINE"
    monitor.update(source=SOURCE, note="U33.4 requires C55. Check actual delay and rapid restart.")
    for ref in ("C51", "C500"):
        keyed[ref].update(
            part="100uF 35V",
            source=old.CAP_URL,
            note="Rubycon " + old.CAP + ". Positive pad 1. Verify leakage and installed clearance.",
        )
    cap = deepcopy(keyed["C53"])
    cap.update(
        ref="C55",
        part=VALUE,
        x=76.2,
        y=1295.4,
        source=CT_URL,
        note=CT_PART + ". Low leakage. Qualify actual delay at 7.25 to 10 s. Do not omit.",
    )
    cap["pins"][0]["net"] = "CT_LINE"
    return parts + [cap]


def lots(owner=True):
    rows = old.lots(owner)
    rows = [r for r in rows if r["placements"] != "A.C500 A.C51"]
    (bulk,) = [r for r in rows if r["placements"] == "A.C54"]
    bulk.update(
        placements="A.C500 A.C51 A.C54",
        paid_qty=10,
        unit=D("0.0674"),
        basis="list",
        nzd_incl_gst=cents(10 * D("0.0674") * FX * TAX),
        source="https://www.lcsc.com/product-detail/C109392.html",
    )
    unit = D("0.1132")
    rows.append(
        dict(
            group="Audio",
            order="TDK " + CT_PART + " 0805 " + VALUE,
            paid_qty=2,
            currency="USD",
            unit=unit,
            basis="list",
            nzd_incl_gst=cents(2 * unit * FX * TAX),
            source=CT_URL,
            placements="A.C55",
        )
    )
    assert sorted(p["ref"] for p in audio()) == sorted(
        ref[2:] for row in rows for ref in row["placements"].split() if ref.startswith("A.")
    )
    return rows


def summary():
    a, b = (json.loads(totals(lots(owner))) for owner in (True, False))
    return {**a, "all_163_factory_nzd": b["total"], "all_163_factory_allowances": b["allowances"]}


def write(name, rows):
    with (ROOT / name).open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    source = old.ROOT / "audio"
    AUDIO.mkdir(exist_ok=True, parents=True)
    for lib in source.glob("*.pretty"):
        shutil.copytree(lib, AUDIO / lib.name, dirs_exist_ok=True)
    shutil.copy(source / "insert.kicad_pro", AUDIO)
    generate(
        AUDIO,
        "C15A",
        "insert",
        audio(),
        [
            (20.32, 17.78, "AFX-1000C C15 / INSERT WITH C14 POWER AND C12 PANEL / REVIEW ONLY"),
            (20.32, 25.4, "C55 AT U33 REQUIRED / C15 FIRMWARE / D24 STRIPE TO A24"),
        ],
        page=(1020, 1570),
        flags=[(v, 76.2 + 127 * i, 1524) for i, v in enumerate(["GND", "+5V", "+3V3", "A24"])],
    )
    for f in (AUDIO / "fp-lib-table", AUDIO / "bom.csv"):
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    subprocess.run(["/usr/bin/python3", ROOT.parent / "c15_route.py"], check=True)
    write("orders.csv", lots())
    info = summary()
    (ROOT / "cost-check.json").write_text(json.dumps(info, indent=2) + "\n")
    shutil.copy(old.ROOT / "quote.py", ROOT)
    with (old.ROOT / "quote.csv").open() as f:
        template = list(csv.DictReader(f))
    for r in template:
        r["estimated_nzd"] = f"{info['by_group'][r['group']]:.2f}"
        r["include"] = r["include"].replace(
            "112 C14 insert parts with R59", "113 C15 insert parts with C55, R59"
        )
    write("quote.csv", template)
