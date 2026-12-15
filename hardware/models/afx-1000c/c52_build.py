"""C52 is a single population change to the C51 PCB and the C49 home kit."""

import csv
import io
from decimal import Decimal
from pathlib import Path

import c51_build
import c52_card
from c50_build import table
from home_c48 import ORIGINAL, PART

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c52"
OLD = "RT0603BRD078K45L"
NEW = "RT0603BRD076K19L"
LABEL = "C52 on C51 S2"


def generate(save=False):
    files, meta = c51_build.generate()
    for path, data in files.items():
        if not path.startswith("power/"):
            continue
        text = data.decode()
        count = (
            2
            if path.endswith(".kicad_sch")
            else int(path.endswith((".kicad_pcb", ".kicad_sym", "bom.csv", "components.json")))
        )
        assert text.count("8.45k 0.1%") == count, path
        # C51 inherited the industrial U5 label even though the home cart uses C grade.
        assert text.count(ORIGINAL) == count and PART not in text, path
        text = text.replace(ORIGINAL, PART)
        text = text.replace("8.45k 0.1%", "6.19k 0.1%")
        if path.endswith(".kicad_pcb"):
            assert text.replace(PART, ORIGINAL).replace("6.19k 0.1%", "8.45k 0.1%").encode() == data
            assert '(property "Value" "6.19k 0.1%"' in text.split('(property "Reference" "R42"')[1][:700]
        if path.endswith(".kicad_sch"):
            text = (
                text.replace('(rev "C51W")', '(rev "C52 on C51 S2")')
                .replace("Standalone RMX - power", "AFX-1000C power")
                .replace("C51 POWER S2 /", "C52 ON C51 POWER S2 /")
                .replace("C49 INSERT / R38", "R42 6.19k / C49 INSERT / R38")
            )
        text = text.replace("C45 lower divider. Use A.R51 lot.", "C52 lower divider. Use A.R63 lot.").replace(
            "C45 upper divider.", "C52 upper divider."
        )
        text = text.replace("C45. Same lot", "Same lot").replace("C45. Check 90", "Check 90")
        text = text.replace(
            "LTFCV. Rising", "Verify C grade on reel (0 to 70 C). LTFCV marking alone is insufficient. Rising"
        )
        files[path] = text.encode()

    def rows(name):
        return list(csv.DictReader(io.StringIO(files[name].decode())))

    cart = rows("estimate.csv")
    positions = rows("positions.csv")
    parts = rows("power-smt.csv")
    # The XH set pays for the four 22 AWG direct leads. The PH allowance is for J3/J24 and screws.
    (ph,) = [r for r in cart if r["placements"] == "W.J4"]
    (xh,) = [r for r in cart if "four 22 AWG XHP-4 leads" in r["order"]]
    assert not xh["placements"] and ph["order"].endswith(". W.J4 direct solder only")
    ph.update(placements="", order=ph["order"].removesuffix(". W.J4 direct solder only"))
    xh.update(placements="W.J4", order=xh["order"] + ". Direct solder on W only")
    by_part = {r["order"]: r for r in cart}
    assert by_part[OLD]["placements"] == "A.R51 A.R72 W.R42" and by_part[NEW]["placements"] == "A.R63"
    by_part[OLD]["placements"] = "A.R51 A.R72"
    by_part[NEW]["placements"] = "A.R63 W.R42"
    assert int(by_part[NEW]["paid_qty"]) >= 2
    assert sum(Decimal(r["nzd_incl_gst"]) for r in cart) == Decimal("797.79")
    for r in parts + positions:
        r["revision"] = LABEL
        if r["mpn"] == OLD:
            assert r.get("refs", r.get("ref")) == "R42"
            r["mpn"] = NEW
            if "source" in r:
                r.update(source=by_part[NEW]["source"], supplier_code="C861530")
    mapping = {ref: r["mpn"] for r in parts for ref in r["refs"].split()}
    assert len(mapping) == len(positions) == 100 and mapping["R42"] == NEW
    for r in positions:
        ref = r["ref"]
        assert r["mpn"] == mapping[ref] and any(
            "W." + ref in line["placements"].split() and line["order"] == r["mpn"] for line in cart
        )
    files.update(
        {"estimate.csv": table(cart), "power-smt.csv": table(parts), "positions.csv": table(positions)}
    )
    files["divider.svg"] = c52_card.draw(positions)
    for name, data in files.items():
        path = ROOT / name
        if save:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        assert path.read_bytes() == data, path
    return files, meta
