"""Regenerate and check the passive C43 variant independently of C42 assembly data."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import c37_shop
import c43_design as design
import c43_overload
import c43_redundancy
import c43_signal
import verify_c38
import verify_c40
from c11_costs import D
from c37_shop import index, natural, table
from c43_design import AUDIO, BASE, ROOT
from verify_c10 import rows


def shopping(out, save):
    pose = index(out / "insert-orientation.csv", "ref")
    paste = c37_shop.artwork(
        out / "insert-plots-REVIEW.zip", "A", pose, layout=("insert", 100, 100, -100, 132, 114, 313)
    )
    parts = index(AUDIO / "bom.csv", "Reference")
    assert pose.keys() == parts.keys()
    old = BASE / "c42"
    lots = {r["supplier_code"] or r["mpn"]: r for r in rows(old / "insert-bom.csv")}
    power = {r["supplier_code"] or r["mpn"]: r for r in rows(BASE / "c40/power-bom.csv")}
    lots["C861088"] = dict(power["C861088"], board="A", refs="")
    changes = {f"R{offset + i}": sku for offset in (410, 430) for i, (_, sku, *_) in design.LADDER.items()}
    selection = []
    for sku, lot in lots.items():
        refs = set(lot["refs"].split()) - design.DROP - changes.keys()
        refs.update(ref for ref, code in changes.items() if code == sku)
        if refs:
            selection.append(
                dict(lot, qty_per_board=str(len(refs)), refs=" ".join(sorted(refs, key=natural)))
            )
    placement = verify_c38.positions(pose, paste, parts, selection, "C43")
    prior = index(old / "insert-positions.csv", "ref")
    for r in placement:
        if r["ref"] not in changes:
            assert dict(r, revision="C42") == prior[r["ref"]]
    manual = []
    for row in rows(old / "non-smt.csv"):
        if row["board"] == "A":
            if row["ref"] in design.DROP:
                continue
            row.update(revision="C43", note=parts[row["ref"]]["Note"])
        manual.append(row)
    assert {r["ref"] for r in manual if r["board"] == "A"} == parts.keys() - paste.keys()
    orders = []
    for row in rows(old / "orders.csv"):
        tags = row["placements"].split()
        remaining = [
            t for t in tags if not (t.startswith("A.") and (t[2:] in changes or t[2:] in design.DROP))
        ]
        for ref, code in changes.items():
            if row["order"] == lots[code]["mpn"]:
                remaining.append("A." + ref)
        if tags and not remaining:
            continue
        row.update(placements=" ".join(remaining), order=row["order"].replace("C42 100 x", "C43 100 x"))
        orders.append(row)
    mapping = {t: r for r in orders for t in r["placements"].split()}
    assert len(mapping) == sum(len(r["placements"].split()) for r in orders) == 432
    assert {t[2:] for t in mapping if t.startswith("A.")} == parts.keys()
    for r in placement:
        order = mapping["A." + r["ref"]]
        assert order["order"] == r["mpn"], (r["ref"], order["order"], r["mpn"])
        assert int(order["paid_qty"]) >= len(order["placements"].split())
    shared = index(old / "shared-lots.csv", "supplier_code")
    shared["C861088"] = dict(
        shared["C723484"],
        supplier_code="C861088",
        value="11.3kΩ",
        mpn=power["C861088"]["mpn"],
        source=power["C861088"]["source"],
        power_refs="W.R23",
    )
    shared.pop("C1790")
    assert shared.keys() == power.keys() & {r["supplier_code"] for r in selection}
    for code, r in shared.items():
        lot = next(l for l in selection if l["supplier_code"] == code)
        assert r["mpn"] == lot["mpn"] == power[code]["mpn"]
        a = ["A." + ref for ref in lot["refs"].split()]
        order = mapping[a[0]]
        allrefs = a + r["power_refs"].split()
        assert set(allrefs) == set(order["placements"].split())
        qty = int(order["paid_qty"])
        r.update(
            insert_refs=" ".join(a),
            installed=str(len(allrefs)),
            buy_once=str(qty),
            extras=str(qty - len(allrefs)),
        )
    total = sum(D(r["nzd_incl_gst"]) for r in orders)
    assert total == D("888.44"), total
    for name, data in [
        ("orders", orders),
        ("shared-lots", list(shared.values())),
        ("non-smt", manual),
        ("insert-bom", selection),
        ("insert-positions", placement),
    ]:
        table(ROOT / (name + ".csv"), data, save)
    return dict(
        insert_smt=len(placement),
        insert_flashes=sum(map(len, paste.values())),
        manual_W_A=len(manual),
        estimated_diy_nzd_including_gst=str(total),
    )


def verify(out, save, spice):
    out.mkdir(parents=True)
    insert = out / "insert"
    insert.mkdir()
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        report, feedback, plots, pins = verify_c38.audit_insert(insert, temp, design, save)
        assert not design.DROP.intersection(pins)
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O2",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-DAFX_C09",
                "-DAFX_C08",
                ROOT / "firmware/test.cpp",
                "-o",
                temp / "frames",
            ],
            check=True,
        )
        subprocess.run([temp / "frames"], check=True)
    cost = shopping(insert, save)
    signal = c43_signal.study(save)
    for script in (ROOT / "bench.py", BASE / "c40/screen.py"):
        subprocess.run(["python3", script, "--test"], check=True)
    power, _ = verify_c40.boards(out, False)
    panel = verify_c40.panel(out)
    result = dict(
        status="HOLD for source, ADC, crosstalk, coil, thermal, mechanical and audio evidence.",
        signal=signal,
        overload=c43_overload.check(spice, save),
        alternative=c43_redundancy.check(save),
        shopping=cost,
        insert=report,
        plots=plots,
        feedback=feedback,
        power=power,
        panel=panel,
    )
    data = json.dumps(result, indent=2) + "\n"
    if save:
        (ROOT / "checks.json").write_text(data)
    assert (ROOT / "checks.json").read_text() == data
    (out / "checks.json").write_text(data)
    return result["status"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", required=True, type=Path)
    p.add_argument("--save", action="store_true")
    p.add_argument("--spice", action="store_true")
    p.add_argument("--archive", type=Path)
    a = p.parse_args()
    if not __debug__ or a.review.exists() or (a.archive and a.archive.exists()):
        p.error("Enable assertions and choose fresh output paths")
    print(verify(a.review, a.save, a.spice))
    if a.archive:
        from c41_package import package

        package(a.review.resolve(), a.archive, rev="c43")
