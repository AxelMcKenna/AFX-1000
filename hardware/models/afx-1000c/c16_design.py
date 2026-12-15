"""C16 insert. Separate A24 and VMID supervision and a shunt reference."""

import csv
import json
import shutil
import subprocess
from copy import deepcopy

import c15_design as prior
from c11_costs import FX, TAX, D, cents, totals

from hardware.electronics.common.flat_schematic import generate

ROOT = prior.ROOT.parent / "c16"
AUDIO = ROOT / "audio"
PART = "TPS3808G18DBVR"
MONITORS = ("U26", "U32", "U33")
R_VALUES = {
    "R57": "4.99k",
    "R58": "3.01k",
    "R501": "7.32k",
    "R60": "2.67k",
    "R51": "4.32k",
    "R52": "3.3k",
    "R53": "150k",
    "R54": "3.01k",
    "R59": "34k",
    "R61": "36.5k",
    "R62": "10k",
    "R63": "33k",
    "R64": "10k",
}


def audio():
    parts = prior.audio()
    fp = {p["ref"]: p for p in parts}
    for ref in MONITORS:
        fp[ref].update(
            part=PART,
            source=prior.SOURCE,
            note="AVR marking. G18 only. Verify sense current and thresholds."
            + (" Fit C55 at CT." if ref == "U33" else ""),
        )
    for ref in ("C414", "C434"):
        fp[ref]["note"] = (
            "Select for <=0.30 uA at actual bias, temperature and engagement time. Measure dry wet-node offset."
        )
    resistor = deepcopy(fp["R501"])
    resistor.update(ref="R60", x=215.9, y=1295.4, note="Top of U32 divider from VREF. R501 is the lower leg.")
    resistor["pins"][1]["net"] = "REF_SENSE"
    fp["R501"]["pins"][0]["net"] = "REF_SENSE"
    fp["U32"]["pins"][4]["net"] = "REF_SENSE"
    fp["R59"]["note"] = "Direct A24 sense only. R54 to ground."
    fp["R51"]["pins"][1]["net"] = "SHUNT"
    fp["R52"]["pins"][0]["net"] = "SHUNT"
    fp["R52"]["pins"][1]["net"] = "VMID"
    fp["R53"]["pins"][1]["net"] = "MID_SENSE"
    fp["U33"]["pins"][2]["net"] = "MID_OK"
    parts.append(resistor)
    for i, (ref, copy, nets) in enumerate(
        [
            ("U34", "U33", ["MID_OK", "GND", "+3V3", None, "MID_SENSE", "+3V3"]),
            ("C56", "C53", ["+3V3", "GND"]),
            ("R61", "R51", ["SHUNT", "SHUNT_FB"]),
            ("R62", "R51", ["SHUNT_FB", "GND"]),
            ("R63", "R51", ["MID_SENSE", "GND"]),
            ("R64", "R51", ["MID_OK", "+3V3"]),
            ("U36", "R51", ["SHUNT", "SHUNT_FB", "GND"]),
        ]
    ):
        part = deepcopy(fp[copy])
        part.update(ref=ref, x=round(355.6 + 139.7 * (i % 5), 2), y=1295.4 + 76.2 * (i // 5), note="")
        if ref == "U34":
            part.update(note="G18. Leave CT open. RESET drives U33 MR with R64 and its internal pull-up.")
        if ref == "U36":
            part.update(
                part="TL431BIDBZR",
                footprint="Package_TO_SOT_SMD:SOT-23",
                source="https://www.ti.com/lit/ds/symlink/tl431.pdf",
                note="DBZ. 1 cathode, 2 REF, 3 anode. Do not fit TL432.",
            )
            part["pins"] = [
                dict(name=name, kind="passive", number=str(n + 1), side="R" if n == 2 else "L")
                for n, name in enumerate(("K", "REF", "A"))
            ]
        for pin, net in zip(part["pins"], nets, strict=True):
            pin["net"] = net
        parts.append(part)
    for p in parts:
        if p["ref"] in R_VALUES:
            p["part"] = R_VALUES[p["ref"]] + " 0.1%"
    return parts


def lots(owner=True):
    rows = prior.lots(owner)
    removed = [r for r in rows if r["placements"] in ("A.U26 A.U33", "A.U32")]
    assert len(removed) == 2 and sum(r["nzd_incl_gst"] for r in removed) == 12
    for row in removed:
        rows.remove(row)
    unit = D(".4576")
    rows.insert(
        7,
        dict(
            group="Audio",
            order=PART,
            paid_qty=4,
            currency="USD",
            unit=unit,
            basis="list",
            nzd_incl_gst=cents(4 * unit * FX * TAX),
            source="https://www.lcsc.com/product-detail/C129330.html",
            placements="A.U26 A.U32 A.U33 A.U34",
        ),
    )
    rows.insert(
        8,
        dict(
            group="Audio",
            order="TL431BIDBZR",
            paid_qty=5,
            currency="USD",
            unit=D(".0698"),
            basis="list",
            nzd_incl_gst=cents(5 * D(".0698") * FX * TAX),
            source="https://www.lcsc.com/product-detail/C41283.html",
            placements="A.U36",
        ),
    )
    for r in rows:
        if "A.C53" in r["placements"].split():
            r["placements"] += " A.C56"
        if "A.R501" in r["placements"].split():
            r["order"] = "Resistor lot including 0.1% ratios and G18 sensing per C16 BOM"
            r["placements"] += " A.R60 A.R61 A.R62 A.R63 A.R64"
        if "A.C414" in r["placements"].split():
            r["order"] += " (screen output pair)"
    assert sorted(p["ref"] for p in audio()) == sorted(
        ref[2:] for r in rows for ref in r["placements"].split() if ref.startswith("A.")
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
    AUDIO.mkdir(exist_ok=True, parents=True)
    for lib in prior.AUDIO.glob("*.pretty"):
        shutil.copytree(lib, AUDIO / lib.name, dirs_exist_ok=True)
    shutil.copy(prior.AUDIO / "insert.kicad_pro", AUDIO)
    generate(
        AUDIO,
        "C16A",
        "insert",
        audio(),
        [
            (20.32, 17.78, "AFX-1000C C16 / INSERT WITH C14 POWER AND C12 PANEL / REVIEW ONLY"),
            (20.32, 25.4, "U26 U32 U33 U34 ALL G18 / C55 REQUIRED / C15 FIRMWARE / D24 BAND TO A24"),
        ],
        page=(1020, 1570),
        flags=[(v, 76.2 + 127 * i, 1524) for i, v in enumerate(["GND", "+5V", "+3V3", "A24"])],
    )
    for f in (AUDIO / "fp-lib-table", AUDIO / "bom.csv"):
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    subprocess.run(["/usr/bin/python3", ROOT.parent / "c16_route.py"], check=True)
    write("orders.csv", lots())
    info = summary()
    (ROOT / "cost-check.json").write_text(json.dumps(info, indent=2) + "\n")
    shutil.copy(prior.ROOT / "quote.py", ROOT)
    with (prior.ROOT / "quote.csv").open() as f:
        template = list(csv.DictReader(f))
    for r in template:
        r["estimated_nzd"] = f"{info['by_group'][r['group']]:.2f}"
        r["include"] = r["include"].replace(
            "113 C15 insert parts with C55, R59",
            "121 C16 insert parts with TL431B and four G18 monitors, screened outputs, C55, R60",
        )
    write("quote.csv", template)
