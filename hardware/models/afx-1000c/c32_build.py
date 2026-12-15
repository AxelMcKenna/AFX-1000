"""C32 uses the C31 latch, two local gate capacitors and a shared Q1/Q2 type."""

import json
import shutil
import tempfile
from copy import deepcopy
from pathlib import Path

from c22_build import FX, TAX, D, cents, estimate, rows, write
from c31_build import ROOT as BEFORE

from hardware.electronics.common.flat_schematic import generate as schematic

BASE = BEFORE.parent
ROOT = BASE / "c32"
AUDIO = ROOT / "audio"
MASTER = BEFORE / "audio"
FET = "AO3400A"
CAP = "CL21B103KBANNNC"
VALUES = {"Q1": FET, "Q2": FET, "R30": "3.9k 1%", "R31": "34k 0.1%", "R55": "1.5k 0.1%", "R56": "34k 0.1%"}
LOTS = [
    (FET, "C20917", 5, "0.0794", "A.Q1 A.Q2"),
    ("0603WAF3901T5E", "C23018", 100, "0.0015", "A.R30"),
    (CAP, "C1710", 50, "0.0067", "A.C34 A.C35"),
]
SHARED = {"ARG03BTC3402": ["A.R31", "A.R56"], "ARG03BTC1501": ["A.R55"]}


def contract():
    parts = json.loads((MASTER / "components.json").read_text())
    d = {p["ref"]: p for p in parts}
    for ref, value in VALUES.items():
        d[ref].update(part=value, source="See c32/orders.csv")
    for ref in ("Q1", "Q2"):
        d[ref].update(
            source="https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf",
            note="AOS SOT-23, pin 1 gate, 2 source, 3 drain. Verify exact A suffix and lot.",
        )
    for ref, x, y, net in [("C34", 914.4, 1524.0, "RELAY_GATE"), ("C35", 76.2, 1600.2, "GATE")]:
        p = deepcopy(d["C21"])
        p.update(
            ref=ref,
            x=x,
            y=y,
            part="10nF X7R 50V 10%",
            note=CAP + ". Require 8 to 12 nF effective.",
            source="https://www.lcsc.com/product-detail/C1710.html",
        )
        p["pins"][0]["net"] = net
        parts.append(p)
    return parts


def orders():
    order = rows(BEFORE / "orders.csv")
    for r in order:
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        r["order"] = r["order"].replace("C31 100 x", "C32 100 x").replace("TVS, FETs, D24", "TVS, D24")
        refs = [
            ref
            for ref in r["placements"].split()
            if ref.removeprefix("A.") not in VALUES or not ref.startswith("A.")
        ]
        refs.extend(SHARED.get(r["order"], []))
        r["placements"] = " ".join(refs)
    for name, code, qty, unit, refs in LOTS:
        order.append(
            dict(
                group="Audio",
                order=name,
                paid_qty=qty,
                currency="USD",
                unit=unit,
                basis="list",
                nzd_incl_gst=cents(FX * TAX * qty * D(unit)),
                source=f"https://www.lcsc.com/product-detail/{code}.html",
                placements=refs,
            )
        )
    assert sorted(
        ref[2:] for r in order for ref in r["placements"].split() if ref.startswith("A.")
    ) == sorted(p["ref"] for p in contract())
    return order


def generate(save=False):
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        a = root / "audio"
        a.mkdir()
        shutil.copy(MASTER / "insert.kicad_pro", a)
        shutil.copytree(MASTER / "RMX_C13.pretty", a / "RMX_C13.pretty")
        schematic(
            a,
            "C32A",
            "insert",
            contract(),
            [
                (20.32, 17.78, "AFX-1000C C32 / INSERT WITH C29 POWER AND C21 PANEL / REVIEW ONLY"),
                (20.32, 25.4, "Q1 Q2 AO3400A / C34 C35 10n / R30 3k9 / R55 1k5 / R31 R56 34k / C15 FIRMWARE"),
            ],
            page=(1020, 1750),
            flags=[
                (v, 76.2 + 127 * i, 1676.4) for i, v in enumerate(["GND", "+5V", "+3V3", "A24", "TIMER_VDD"])
            ],
        )
        f = a / "fp-lib-table"
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
        order = orders()
        write(root / "orders.csv", order)
        info = estimate(order)
        (root / "cost-check.json").write_text(info)
        cost = json.loads(info)
        quote = rows(BEFORE / "quote.csv")
        for r in quote:
            r["estimated_nzd"] = f"{cost['by_group'][r['group']]:.2f}"
            r["include"] = (
                r["include"]
                .replace(
                    "134 C31 insert parts with", "136 C32 insert parts with AOS AO3400A at Q1/Q2, C34/C35,"
                )
                .replace("C31 100x100", "C32 100x100")
            )
        write(root / "quote.csv", quote)
        for name in ("quote.py", "sequence.py", "sequence.csv", "dropout.py"):
            shutil.copy(BEFORE / name, root)
        if save:
            shutil.copytree(root, ROOT, dirs_exist_ok=True)
        for file in root.rglob("*"):
            if file.is_file():
                assert file.read_bytes() == (ROOT / file.relative_to(root)).read_bytes(), file
        return cost


if __name__ == "__main__":
    print(generate(True))
