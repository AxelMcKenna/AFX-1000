"""C17 reference limits and timer supply. Derive the replacement insert from C16."""

import csv
import json
import shutil
import subprocess
from copy import deepcopy

import c16_design as prior
from c11_costs import FX, TAX, D, cents, totals

from hardware.electronics.common.flat_schematic import generate

ROOT = prior.ROOT.parent / "c17"
AUDIO = ROOT / "audio"
WINDOW = "TPS3700DDCR"
RESERVOIR = "CL21A106KAYNNNE"


def audio():
    parts = prior.audio()
    keyed = {p["ref"]: p for p in parts}

    def wire(p, nets):
        for pin, n in zip(p["pins"], nets, strict=True):
            pin["net"] = n

    keyed["R51"]["part"] = "8.45k 0.1%"
    keyed["R53"]["part"] = "309k 0.1%"
    keyed["R63"]["part"] = "6.19k 0.1%"
    keyed["U33"]["pins"][5]["net"] = "TIMER_VDD"
    for idx in (2, 4):
        keyed["U29"]["pins"][idx]["net"] = "LINE_BIAS"
    monitor = keyed["U34"]
    monitor.update(
        part=WINDOW,
        source="https://www.ti.com/lit/ds/symlink/tps3700.pdf",
        footprint="Package_TO_SOT_SMD:TSOT-23-6",
        note="PXVQ. Both open drains pull U33 MR low. DDC footprint. Pin 1 lower right.",
    )
    for pin, name, kind in zip(
        monitor["pins"],
        ("OUTA", "GND", "INA+", "INB-", "VDD", "OUTB"),
        ("open_collector", "power_in", "input", "input", "power_in", "open_collector"),
        strict=True,
    ):
        pin.update(name=name, kind=kind)
    wire(monitor, ["MID_OK", "GND", "MID_SENSE", "OV_SENSE", "+3V3", "MID_OK"])
    for i, (ref, copy, nets, value) in enumerate(
        [
            ("R65", "R53", ["SHUNT", "OV_SENSE"], "309k 0.1%"),
            ("R66", "R63", ["OV_SENSE", "GND"], "10k 0.1%"),
            ("R67", "R64", ["+3V3", "TIMER_VDD"], "2.67k 0.1%"),
            ("C57", "C56", ["TIMER_VDD", "GND"], "10uF 25V X5R 10%"),
            ("C58", "C56", ["TIMER_VDD", "GND"], None),
            ("R68", "R53", ["VMID", "BIAS_FIRST"], "499k 0.1%"),
            ("R69", "R53", ["BIAS_FIRST", "BIAS_FILTERED"], "1M 0.1%"),
            ("R70", "R53", ["BIAS_FILTERED", "LINE_BIAS"], "1.5k 0.1%"),
            ("C59", "C56", ["BIAS_FIRST", "GND"], "100nF 50V C0G 5%"),
            ("C60", "C56", ["BIAS_FILTERED", "GND"], "100nF 50V C0G 5%"),
            ("R71", "R53", ["SHUNT", "MID_SENSE"], "309k 0.1%"),
            ("R72", "R51", ["A24", "SHUNT"], "8.45k 0.1%"),
            ("U37", "U25", ["MID_OK", "GND", "+3V3", None, "+3V3", "TIMER_VDD"], None),
        ]
    ):
        p = deepcopy(keyed[copy])
        p.update(ref=ref, x=round(76.2 + (i % 7) * 139.7, 2), y=round(1447.8 + 76.2 * (i // 7), 2), note="")
        if value:
            p["part"] = value
        if ref == "U37":
            p.update(note="G33, not G18. Leave CT open. SENSE and MR follow unfiltered logic.")
        if ref in ("C59", "C60"):
            p.update(
                note="1206CG104J500NT. Preserve C0G and verify insulation after cleaning.",
                source="https://www.lcsc.com/product-detail/C46348.html",
                footprint="Capacitor_SMD:C_1206_3216Metric",
            )
        if ref == "C57":
            p.update(
                note=RESERVOIR + ". Qualify 4.0 to 12 uF effective over voltage, age and temperature.",
                source="https://www.lcsc.com/product-detail/C15850.html",
            )
        wire(p, nets)
        parts.append(p)
    return parts


def lots(owner=True):
    """Apply each loose-part minimum once, keeping factory inventory separate."""
    rows = prior.lots(owner)
    for r in rows:
        links = r["placements"].split()
        if "A.U25" in links:
            r["placements"] += " A.U37"
        if "A.U33" in links:
            r["placements"] = "A.U26 A.U32 A.U33"
        if "A.R64" in links:
            r["placements"] += " A.R65 A.R66 A.R67 A.R68 A.R69 A.R70 A.R71 A.R72"
        if "A.C56" in links:
            r["placements"] += " A.C58"
    rows.append(dict(group="Audio", placements="A.U34 A.C57 A.C59 A.C60"))
    parts = {"A." + p["ref"]: p for p in audio()}
    with (ROOT / "sourcing.csv").open() as f:
        offers = list(csv.DictReader(f))
    index = {ref: i for i, offer in enumerate(offers) for ref in offer["placements"].split()}
    assert len(index) == sum(len(o["placements"].split()) for o in offers)
    assert len({o["code"] for o in offers}) == len(offers)
    assert all(ref in index for ref in parts if ref.startswith("A.R"))
    result, used = [], set()
    for r in rows:
        refs = r["placements"].split()
        if r.get("order", "").startswith("AV-5 "):
            refs = ["RCA"]
        if not any(ref in index for ref in refs):
            assert "lcsc.com" not in r["source"]
            result.append(r)
            continue
        for ref in refs:
            i = index[ref]
            if i in used:
                continue
            used.add(i)
            offer = offers[i]
            positions = offer["placements"].split()
            assert set(positions) <= set(refs)
            for pos in positions:
                if pos.startswith("A.R"):
                    part = parts[pos]
                    assert "R_0603_" in part["footprint"]
                    assert offer["ohms"] == part["part"].split()[0].lower()
                    assert D(offer["tolerance_pct"]) <= (D(".1") if "0.1%" in part["part"] else 1)
                elif pos.startswith("A.U"):
                    assert offer["mpn"].split(",")[0] == parts[pos]["part"].split(",")[0]
            minimum = int(offer["min_buy"])
            needed = {"RCA": 4, "W.F1": 2, "A.J_PWR1": 2}.get(ref, len(positions))
            qty = ((needed + minimum - 1) // minimum) * minimum
            assert 0 < int(offer["tier_qty"]) <= qty <= int(offer["stock_snapshot"])
            unit = D(offer["unit_usd"])
            assert unit > 0
            result.append(
                dict(
                    group=r["group"],
                    order=r["order"]
                    if ref.startswith("P.") or ref == "RCA" or r["group"] == "Assembly"
                    else offer["mpn"],
                    paid_qty=qty,
                    currency="USD",
                    unit=unit,
                    basis="list",
                    nzd_incl_gst=cents(qty * unit * FX * TAX),
                    source=f"https://www.lcsc.com/product-detail/{offer['code']}.html",
                    placements="" if ref == "RCA" else offer["placements"],
                )
            )
    assert used == set(range(len(offers))), [o for i, o in enumerate(offers) if i not in used]
    assert sorted(parts) == sorted(t for r in result for t in r["placements"].split() if t.startswith("A."))
    return result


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
        "C17A",
        "insert",
        audio(),
        [
            (20.32, 17.78, "AFX-1000C C17 / INSERT WITH C14 POWER AND C12 PANEL / REVIEW ONLY"),
            (20.32, 25.4, "U34 TPS3700 / U37 G33 / C55 REQUIRED / C15 FIRMWARE / D24 BAND TO A24"),
        ],
        page=(1020, 1660),
        flags=[(v, 76.2 + 127 * i, 1600.2) for i, v in enumerate(["GND", "+5V", "+3V3", "A24", "TIMER_VDD"])],
    )
    for f in (AUDIO / "fp-lib-table", AUDIO / "bom.csv"):
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    subprocess.run(["/usr/bin/python3", ROOT.parent / "c17_route.py"], check=True)
    write("orders.csv", lots())
    info = summary()
    (ROOT / "cost-check.json").write_text(json.dumps(info, indent=2) + "\n")
    shutil.copy(prior.ROOT / "quote.py", ROOT)
    with (prior.ROOT / "quote.csv").open() as f:
        template = list(csv.DictReader(f))
    for r in template:
        r["estimated_nzd"] = f"{info['by_group'][r['group']]:.2f}"
        r["include"] = r["include"].replace(
            "121 C16 insert parts with TL431B and four G18 monitors",
            "134 C17 insert parts with TL431B, TPS3700, three G18 and three G33 monitors, qualified C57 and C0G C59/C60",
        )
    write("quote.csv", template)
