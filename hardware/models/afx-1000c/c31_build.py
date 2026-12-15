"""C31 insert. Move the Schmitt receiver onto the latch supply."""

import json
import shutil
import tempfile
from pathlib import Path

from c22_build import FX, TAX, D, cents, estimate, rows, write

from hardware.electronics.common.flat_schematic import generate as schematic

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c31"
AUDIO = ROOT / "audio"
PREV = BASE / "c29"
MASTER = BASE / "c19/audio"
OLD = "74HCT14D,653"
NEW = "SN74LVC1G17DBVR"
SOURCE = "https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf"
NOTE = "TI DBV SOT-23-5. Non-inverting Schmitt. Leave pad 1 open. Match top code to reel."
VALUES = {"R29": "10k 1%", "R30": "4.7k 1%", "R31": "47k 1%"}


def contract():
    parts = json.loads((MASTER / "components.json").read_text())
    d = {p["ref"]: p for p in parts}
    u = d["U35"]
    assert u["part"] == OLD
    pins = [dict(pin) for pin in d["U23"]["pins"]]
    pins[0].update(name="NC", net=None, kind="passive")
    pins[1].update(net="RELAY_PERMISSION")
    pins[3].update(net="CONTACTS_DRIVE")
    u.update(part=NEW, source=SOURCE, note=NOTE, footprint=d["U23"]["footprint"], pins=pins)
    d["C33"]["pins"][0]["net"] = "+3V3"
    for ref, value in VALUES.items():
        d[ref].update(part=value, source="See c31/orders.csv")
    return parts


def generate(save=False):
    if save:
        AUDIO.mkdir(parents=True, exist_ok=True)

    def file(path, data):
        if save:
            path.parent.mkdir(exist_ok=True)
            path.write_text(data)
        assert path.read_text() == data, path

    def table(path, items):
        if save:
            write(path, items)
        assert rows(path) == [{k: str(v) for k, v in item.items()} for item in items]

    parts = contract()
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        shutil.copy(MASTER / "insert.kicad_pro", tmp)
        shutil.copytree(MASTER / "RMX_C13.pretty", tmp / "RMX_C13.pretty")
        schematic(
            tmp,
            "C31A",
            "insert",
            parts,
            [
                (20.32, 17.78, "AFX-1000C C31 / INSERT WITH C29 POWER AND C21 PANEL / REVIEW ONLY"),
                (20.32, 25.4, "U35 DBV AND C33 ON 3V3 / R29 10k / R30 4k7 / R31 47k / C15 FIRMWARE"),
            ],
            page=(1020, 1660),
            flags=[
                (v, 76.2 + 127 * i, 1600.2) for i, v in enumerate(["GND", "+5V", "+3V3", "A24", "TIMER_VDD"])
            ],
        )
        for path in tmp.rglob("*"):
            if path.is_file():
                file(AUDIO / path.relative_to(tmp), path.read_text().replace("KICAD10_", "KICAD9_"))
    order = rows(PREV / "orders.csv")
    for r in order:
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        r["order"] = (
            r["order"]
            .replace("C19 100 x", "C31 100 x")
            .replace("TI parcel for U6-U10 and U13-U15", "TI parcel for W.U6-U10, W.U13-U15 and A.U35")
        )
        lots = {"ARG03BTC1002": "A.R29", "0603WAF4701T5E": "A.R30", "0603WAF4702T5E": "A.R31"}
        codes = [x for x in r["placements"].split() if x not in lots.values()]
        if r["group"] == "Audio" and r["order"] in lots:
            codes.append(lots[r["order"]])
        r["placements"] = " ".join(codes)
        if r["placements"] == "A.U35":
            assert r["order"] == OLD
            r.update(
                order=NEW,
                paid_qty=1,
                unit="0.141",
                nzd_incl_gst=cents(FX * TAX * D("0.141")),
                source="https://www.ti.com/product/SN74LVC1G17/part-details/SN74LVC1G17DBVR",
            )
    assert sum(r["order"] == NEW for r in order) == 1
    assert sorted(
        ref[2:] for r in order for ref in r["placements"].split() if ref.startswith("A.")
    ) == sorted(p["ref"] for p in parts)
    table(ROOT / "orders.csv", order)
    data = estimate(order)
    file(ROOT / "cost-check.json", data)
    cost = json.loads(data)
    quote = rows(PREV / "quote.csv")
    for r in quote:
        r["estimated_nzd"] = f"{cost['by_group'][r['group']]:.2f}"
        r["include"] = (
            r["include"]
            .replace("134 C19 insert parts with", "134 C31 insert parts with TI SN74LVC1G17DBVR at U35,")
            .replace("C19 100x100", "C31 100x100")
        )
    table(ROOT / "quote.csv", quote)
    file(ROOT / "quote.py", (PREV / "quote.py").read_text())
    return cost


if __name__ == "__main__":
    print(generate(True))
