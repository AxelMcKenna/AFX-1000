"""Regenerate and check the passive C44 variant independently of C43 assembly data."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import c37_shop
import c44_design as design
import c44_signal
import verify_c38
import verify_c40
from c11_costs import D
from c37_shop import index, natural, table
from c44_design import BASE, ROOT
from verify_c10 import rows


def shopping(out, save):
    changes = {
        f"R{first + i}": design.SERIES if i < 5 else design.RETURN
        for first in design.BANKS.values()
        for i in range(10)
    }
    return reconcile(out, save, design, changes, "c43", "c43", "c40", 140, 440, "877.25")


def reconcile(
    out,
    save,
    model,
    changes,
    prior,
    order_set,
    psu,
    placements,
    tags_expected,
    estimate,
    *,
    power_pose=None,
    power_revision=None,
):
    revision = getattr(model, "PCB_REVISION", model.ROOT.name.upper())
    prior_revision = getattr(model, "PRIOR_REVISION", prior.upper())
    old = BASE / prior
    purchases = BASE / order_set
    pose = index(out / "insert-orientation.csv", "ref")
    paste = c37_shop.artwork(
        out / "insert-plots-REVIEW.zip",
        "A",
        pose,
        layout=("insert", 100, 100, -100, placements, *getattr(model, "INSERT_LANDS", (122, 323))),
    )
    parts = index(model.AUDIO / "bom.csv", "Reference")
    assert pose.keys() == parts.keys()
    lots = {r["supplier_code"] or r["mpn"]: r for r in rows(old / "insert-bom.csv")}
    power = {r["supplier_code"] or r["mpn"]: r for r in rows(BASE / psu / "power-bom.csv")}
    selection = []
    for sku, lot in lots.items():
        refs = set(lot["refs"].split()) - model.DROP - changes.keys()
        refs.update(ref for ref, code in changes.items() if code == sku)
        if refs:
            selection.append(
                dict(lot, qty_per_board=str(len(refs)), refs=" ".join(sorted(refs, key=natural)))
            )
    placement = verify_c38.positions(pose, paste, parts, selection, revision)
    prior_map = index(old / "insert-positions.csv", "ref")
    for r in placement:
        if r["ref"] not in changes:
            assert dict(r, revision=prior_revision) == prior_map[r["ref"]]
    manual = []
    for row in rows(purchases / "non-smt.csv"):
        if row["board"] == "A":
            if row["ref"] in model.DROP:
                continue
            row.update(revision=revision, note=parts[row["ref"]]["Note"])
            if revision == "C46-M1" and row["operation"] == "Optional insert through-hole":
                row["operation"] = "Required through-hole"
        elif power_pose is not None:
            assert row["board"] == "W" and power_revision
            pos = power_pose[row["ref"]]
            assert row["marked_pad"] == pos["marked_pad"] and row["side"] == pos["side"]
            row.update(revision=power_revision, pad_x_mm=pos["pad_x"], pad_y_mm=pos["pad_y"])
        manual.append(row)
    assert {r["ref"] for r in manual if r["board"] == "A"} == parts.keys() - paste.keys()
    orders = []
    mechanical = dict(getattr(model, "MECHANICAL_LOTS", {}))
    for row in rows(purchases / "orders.csv"):
        tags = row["placements"].split()
        remaining = [
            t for t in tags if not (t.startswith("A.") and (t[2:] in changes or t[2:] in model.DROP))
        ]
        for ref, code in changes.items():
            if row["order"] == lots[code]["mpn"]:
                remaining.append("A." + ref)
        if tags and not remaining:
            continue
        row.update(
            placements=" ".join(remaining),
            order=row["order"].replace(prior_revision + " 100 x", revision + " 100 x"),
        )
        if revision == "C44" and row["order"] == "IM21GR":
            assert remaining == ["A.K3"] and row["unit"] == "11.18950"
            row.update(paid_qty="1", nzd_incl_gst="11.19")
        if row["order"] in mechanical:
            row["order"] = mechanical.pop(row["order"])
        orders.append(row)
    assert not mechanical
    mapping = {t: r for r in orders for t in r["placements"].split()}
    assert len(mapping) == sum(len(r["placements"].split()) for r in orders) == tags_expected
    assert {t[2:] for t in mapping if t.startswith("A.")} == parts.keys()
    for r in placement:
        order = mapping["A." + r["ref"]]
        assert order["order"] == r["mpn"], (r["ref"], order["order"], r["mpn"])
        assert int(order["paid_qty"]) >= len(order["placements"].split())
    shared = index(purchases / "shared-lots.csv", "supplier_code")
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
    assert total == D(estimate), total
    for name, data in [
        ("orders", orders),
        ("shared-lots", list(shared.values())),
        ("non-smt", manual),
        ("insert-bom", selection),
        ("insert-positions", placement),
    ]:
        table(model.ROOT / (name + ".csv"), data, save)
    return dict(
        insert_smt=len(placement),
        insert_flashes=sum(map(len, paste.values())),
        manual_W_A=len(manual),
        estimated_diy_nzd_including_gst=str(total),
    )


def audit(out, save, spice, *, model=design, price=shopping, entry=()):
    insert = out / "insert"
    insert.mkdir()
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        report, feedback, plots, pins = verify_c38.audit_insert(insert, temp, model, save, entry=entry)
        assert not model.DROP.intersection(pins)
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
    cost = price(insert, save)
    c44_signal.population(model.ROOT)
    signal = c44_signal.study(save and model == design, spice)
    subprocess.run(["python3", ROOT / "bench.py", "--test"], check=True)
    return dict(signal=signal, shopping=cost, insert=report, plots=plots, feedback=feedback)


def verify(out, save, spice):
    out.mkdir(parents=True)
    audio = audit(out, save, spice)
    subprocess.run(["python3", BASE / "c40/screen.py", "--test"], check=True)
    power, _ = verify_c40.boards(out, False)
    panel = verify_c40.panel(out)
    result = dict(
        status="HOLD for source, ADC, crosstalk, coil, thermal, mechanical and audio evidence.",
        **audio,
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

        package(a.review.resolve(), a.archive, rev="c44")
