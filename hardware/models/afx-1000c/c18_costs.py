"""C18 assembly option for unchanged C17 electronics. All purchases are for one build."""

import json
from pathlib import Path

import c17_design as previous
from c11_costs import FX, TAX, D, cents, totals
from verify_c10 import rows

ROOT = Path(__file__).resolve().parent / "c18"
PANEL = ROOT.parent / "c12/controller"
STENCIL = "https://jlcpcb.com/pcb-stencil"


def placements(owner):
    # Both builds retain U16 on the factory stencil.
    bom, positions = (rows(PANEL / f"{name}.csv") for name in ("assembly-bom", "positions"))
    if owner:
        bom = [r for r in bom if r["Designator"] != "U15"]
        positions = [r for r in positions if r["Designator"] != "U15"]
    refs = sorted(ref for r in bom for ref in r["Designator"].split(","))
    assert refs == sorted(r["Designator"] for r in positions)
    assert len(refs) == len(set(refs)) == 163 - int(owner) and "U16" in refs
    assert ("U15" in refs) != owner
    return bom, positions


def lots(owner=True):
    schedule = previous.lots(False)
    offers = {r["placements"]: r for r in rows(ROOT / "sourcing.csv")}
    assert set(offers) == {"P.U15", "A.K1"}
    library = {r["code"]: r for r in rows(PANEL / "sourcing.csv")}
    bom, _ = placements(owner)
    factory = {r["LCSC Part #"]: r["Designator"].split(",") for r in bom}
    assert len(bom) == len(factory)
    assert all(2 * len(refs) <= int(library[k]["snapshot_stock"]) for k, refs in factory.items())
    counts = {
        "Extended feeder": sum(library[k]["class"] == "Extended" for k in factory),
        "SMT joints": 2 * sum(len(refs) * int(library[k]["joints"]) for k, refs in factory.items()),
        "QFN inspection": 2 * sum(ref in ("U1", "U15") for refs in factory.values() for ref in refs),
    }
    assert counts == {
        "Extended feeder": 4 - int(owner),
        "SMT joints": 1130 - 40 * owner,
        "QFN inspection": 4 - 2 * owner,
    }
    for r in schedule:
        ref = r["placements"]
        if ref == "A.K1" or (ref == "P.U15" and owner):
            o = offers[ref]
            assert o["mpn"] == {"P.U15": "MPR121QR2", "A.K1": "G5V-2-DC5"}[ref]
            assert int(o["min_buy"]) == int(o["tier_qty"]) == 1 <= int(o["stock_snapshot"])
            r.update(
                group="Audio" if ref == "A.K1" else "Panel",
                order=o["mpn"],
                paid_qty=1,
                currency="USD",
                basis="list",
                unit=D(o["unit_usd"]),
                source=f"https://www.lcsc.com/product-detail/{o['code']}.html",
            )
        elif r["group"] == "Panel SMT":
            code = r["source"].split("/")[-1]
            assert r["paid_qty"] == 2 * len(factory[code])
            assert r["placements"].split() == ["P." + i for i in factory.pop(code)]
        elif r["order"] in counts:
            r["paid_qty"] = counts.pop(r["order"])
        elif r["order"].startswith("Power paste"):
            r.update(
                order="100 mm frameless stencil, power and U15 tab"
                if owner
                else "100 mm frameless stencil, power only",
                unit=D("3"),
                source=STENCIL,
                basis="allowance",
            )
        else:
            continue
        r["nzd_incl_gst"] = cents(D(str(r["unit"])) * r["paid_qty"] * FX * TAX)
    assert not factory and not counts
    return schedule


def outputs():
    order = lots()
    info = json.loads(totals(order))
    info["factory_163_nzd"] = json.loads(totals(lots(False)))["total"]
    info["with_one_spare_U15_nzd"] = float(
        D(str(info["total"])) + next(r["nzd_incl_gst"] for r in order if r["placements"] == "P.U15")
    )
    info["factory_fitted_per_panel"] = len(placements(True)[1])
    template = rows(previous.ROOT / "quote.csv")
    changes = {
        "Panel": "Loose MPR121QR2, controls, displays, RCA, magnet, hardware, overlay, adhesive and 1 kg spool. Include consumables for local reflow and inspection.",
        "Fabrication": "Five each 326x149 mm 2L panel, 100x100 mm 4L insert, 94x58 mm 2L power. Include custom frameless shared foil, two designs, profile and tooling.",
        "Panel assembly": "Two of five panels. 162 placements each, including U16 but omitting U15. Include factory stencil, setup, feeders, inspection, handling and attrition.",
        "Panel SMT": "Both panels including AS5600-ASOT, minimum buys and losses. Confirm allocation for the lever sensor and LP5866.",
    }
    for row in template:
        row["estimated_nzd"] = f"{info['by_group'][row['group']]:.2f}"
        row["include"] = changes.get(row["group"], row["include"])
    bom, positions = placements(True)
    return info, {
        "orders.csv": order,
        "quote.csv": template,
        "panel/assembly-bom.csv": bom,
        "panel/positions.csv": positions,
    }


def validate(write=False):
    info, files = outputs()
    for name, records in files.items():
        path = ROOT / name
        if write:
            previous.write(path, records)
        assert rows(path) == [{k: str(v) for k, v in row.items()} for row in records]
    cost = ROOT / "cost-check.json"
    if write:
        cost.write_text(json.dumps(info, indent=2) + "\n")
    assert json.loads(cost.read_text()) == info
    return info


if __name__ == "__main__":
    print(validate(write=True))
