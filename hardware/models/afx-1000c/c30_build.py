"""C30 stereo insert. The AHCT part and revision legend are the only PCB changes."""

import json
from pathlib import Path

from c22_build import FX, TAX, D, cents, estimate, rows, write

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c30"
AUDIO = ROOT / "audio"
PREV = BASE / "c29"
MASTER = BASE / "c19/audio"
OLD = "74HCT14D,653"
NEW = "SN74AHCT14DR"
SOURCE = "https://www.ti.com/lit/ds/symlink/sn74ahct14.pdf"
NOTE = "TI SOIC-14 marked AHCT14. Inspect pin 1 and the reel. No HC, HCT or AHC substitution."


def contract():
    parts = json.loads((MASTER / "components.json").read_text())
    (u,) = [p for p in parts if p["ref"] == "U35"]
    assert u["part"] == OLD
    u.update(part=NEW, source=SOURCE, note=NOTE)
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

    for src in MASTER.rglob("*"):
        if (
            not src.is_file()
            or src.suffix not in (".kicad_pro", ".kicad_sch", ".kicad_pcb", ".kicad_mod", ".kicad_sym")
            and src.name not in ("fp-lib-table", "sym-lib-table")
        ):
            continue
        s = src.read_text()
        if src.suffix == ".kicad_pcb":
            assert s.count(OLD) == s.count("C19    DUAL RANGE") == 1
            s = s.replace("C19    DUAL RANGE", "C30    DUAL RANGE")
        elif src.suffix == ".kicad_sch":
            assert s.count(OLD) == 2
            s = s.replace('(rev "C19")', '(rev "C30")').replace(
                "https://assets.nexperia.com/documents/data-sheet/74HC_HCT14.pdf", SOURCE
            )
        file(AUDIO / src.relative_to(MASTER), s.replace(OLD, NEW))
    parts = contract()
    file(AUDIO / "components.json", json.dumps(parts, indent=2) + "\n")
    table(
        AUDIO / "bom.csv",
        [
            dict(
                Reference=p["ref"],
                Part_or_value=p["part"],
                Footprint=p["footprint"],
                Source=p["source"],
                Note=p["note"],
            )
            for p in parts
        ],
    )
    order = rows(PREV / "orders.csv")
    for r in order:
        r["nzd_incl_gst"] = D(r["nzd_incl_gst"])
        r["order"] = (
            r["order"]
            .replace("C19 100 x", "C30 100 x")
            .replace("TI parcel for U6-U10 and U13-U15", "TI parcel for W.U6-U10, W.U13-U15 and A.U35")
        )
        if r["placements"] == "A.U35":
            assert r["order"] == OLD
            r.update(
                order=NEW,
                paid_qty=1,
                unit="0.471",
                nzd_incl_gst=cents(FX * TAX * D("0.471")),
                source="https://www.ti.com/product/SN74AHCT14/part-details/SN74AHCT14DR",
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
            .replace("134 C19 insert parts with", "134 C30 insert parts with TI SN74AHCT14DR at U35,")
            .replace("C19 100x100", "C30 100x100")
        )
    table(ROOT / "quote.csv", quote)
    file(ROOT / "quote.py", (PREV / "quote.py").read_text())
    return cost


if __name__ == "__main__":
    print(generate(True))
