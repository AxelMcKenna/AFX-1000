"""Verify C40 S2 power, the C39 insert and the C21 panel as one review set."""

import argparse
import json
import shutil
import subprocess
import tempfile
from decimal import Decimal
from pathlib import Path

import c31_probes
import c37_shop
import c40_design as d
import c40_fault
import verify_c39
from c12_design import contract as panel_contract
from c37_shop import index, table
from c40_design import BASE, POWER, ROOT
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import plots, run
from verify_c33 import artwork

OLD = BASE / "c37"
INSERT = BASE / "c39"
PANEL = BASE / "c21/controller"
REV = "C40 S2"
MOVE = {"R40": "R36", "R41": "R21", "R42": "R21"}


def reconcile(out, save):
    pose = index(out / "power-orientation.csv", "ref")
    paste = c37_shop.artwork(out / "power-plots-REVIEW.zip", "W", pose)
    parts = index(POWER / "bom.csv", "Reference")
    service = index(ROOT / "service.csv", "ref")
    assert pose.keys() == parts.keys() and service.keys() == paste.keys()
    old = OLD / "shop"
    lots = rows(old / "power-bom.csv")
    sources = {r: lot for lot in lots for r in lot["refs"].split()}
    assert sources.keys() == paste.keys()
    orders = rows(INSERT / "orders.csv")
    owner = [dict(r, revision=REV) for r in rows(old / "non-smt.csv") if r["board"] == "W"]
    assert {r["ref"] for r in owner} == pose.keys() - paste.keys()
    for ref in pose:
        assert pose[ref]["value"] == parts[ref]["Part_or_value"]
    (board,) = [r for r in orders if r["order"].startswith("C37D S2 94")]
    board["order"] = board["order"].replace("C37D S2", REV)
    for ref, source in MOVE.items():
        tag = "W." + ref
        (previous,) = [r for r in orders if tag in r["placements"].split()]
        assert sources[ref]["refs"] == ref and previous["order"] == sources[ref]["mpn"]
        previous["placements"] = " ".join(t for t in previous["placements"].split() if t != tag)
        (new,) = [r for r in orders if "W." + source in r["placements"].split()]
        assert new["order"] == sources[source]["mpn"]
        new["placements"] += " " + tag
        assert len(new["placements"].split()) <= int(new["paid_qty"])
        lots.remove(sources[ref])
        lot = sources[source]
        lot["refs"] += " " + ref
        lot["qty_per_board"] = str(len(lot["refs"].split()))
    for lot in lots:
        lot["revision"] = REV
        assert len(lot["refs"].split()) == int(lot["qty_per_board"])
    assigned = {r: lot for lot in lots for r in lot["refs"].split()}
    assert assigned.keys() == paste.keys() and sum(int(l["qty_per_board"]) for l in lots) == 100
    positions = rows(old / "power-positions.csv")
    assert len(positions) == 100 and {r["ref"] for r in positions} == paste.keys()
    for r in positions:
        ref = r["ref"]
        r.update(revision=REV, mpn=assigned[ref]["mpn"])
        t = pose[ref]
        assert r["side"] == "Top" and t["side"] == "F.Cu"
        assert r["marked_pad"] == t["marked_pad"] and r["kicad_deg"] == t["rotation"]
        assert int(r["paste_flashes"]) == len(paste[ref])
        assert all(r[col + "_mm"] == t[col] for col in ("origin_x", "origin_y", "pad_x", "pad_y"))
        assert assigned[ref]["footprint"] == parts[ref]["Footprint"]
    tags = [tag for r in orders for tag in r["placements"].split()]
    assert len(set(tags)) == len(tags) == 444
    assert {t[2:] for t in tags if t.startswith("W.")} >= parts.keys()
    by_ref = {t: r for r in orders for t in r["placements"].split()}
    for ref in MOVE:
        assert by_ref["W." + ref]["order"] == assigned[ref]["mpn"]
    # Reconcile common SMT lots from both current boards. C504 is the third
    # 4.7 uF part and the three old monitor strips now serve only the insert.
    shared = []
    known = [r for r in rows(INSERT / "insert-bom.csv") if r["supplier_code"]]
    insert = {r["supplier_code"]: r for r in known}
    assert len(known) == len(insert)
    basket = index(OLD / "sourcing.csv", "sku")
    for lot in lots:
        code = lot["supplier_code"]
        if code not in insert:
            continue
        a = insert[code]
        assert lot["mpn"] == a["mpn"] == basket[code]["model"]
        wrefs = ["W." + s for s in lot["refs"].split()]
        arefs = ["A." + s for s in a["refs"].split()]
        order = by_ref[wrefs[0]]
        assert set(wrefs + arefs) == set(order["placements"].split())
        count = len(wrefs + arefs)
        qty = int(order["paid_qty"])
        assert qty >= max(count, int(basket[code]["minimum_qty"]))
        shared.append(
            dict(
                supplier_code=code,
                maker=lot["maker"],
                mpn=lot["mpn"],
                value=basket[code]["value"],
                power_refs=" ".join(wrefs),
                insert_refs=" ".join(arefs),
                installed=count,
                buy_once=qty,
                extras=qty - count,
                source=lot["source"],
            )
        )
    assert {"C76651", "C309083"} <= {r["supplier_code"] for r in shared}
    total = sum(Decimal(r["nzd_incl_gst"]) for r in orders)
    assert total == Decimal("892.11")
    audio_manual = rows(INSERT / "non-smt.csv")
    for row in audio_manual:
        if row["ref"] == "K1":
            assert "C37D S2" in row["note"]
            row["note"] = row["note"].replace("C37D S2", "C40 S2")
    assert len(audio_manual) == 22
    for name, data in (
        ("power-bom", lots),
        ("power-positions", positions),
        ("non-smt", owner + audio_manual),
        ("orders", orders),
        ("shared-lots", shared),
    ):
        table(ROOT / (name + ".csv"), data, save)
    return dict(
        placements=len(positions),
        manual=len(owner),
        flashes=sum(map(len, paste.values())),
        power_lots=len(lots),
        shared_lots=len(shared),
        estimated_diy_nzd_including_gst=str(total),
    )


def boards(out, save):
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        cmd = ["/usr/bin/python3", BASE / "c40_inspect.py", tmp]
        report = json.loads(subprocess.check_output(cmd + (["--save"] if save else [])))
        check(POWER, "power", d.contract(), tmp)
        for test in ("erc", "drc"):
            r = json.loads((tmp / test).read_text())
            assert all(not r.get(k) for k in ("violations", "unconnected_items", "schematic_parity"))
        shutil.copy(tmp / "power-orientation.csv", out)
        report["plots"] = plots(tmp, out, "power", POWER / "power.kicad_pcb")
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / "power-schematic.pdf",
            POWER / "power.kicad_sch",
        )
        prior = tmp / "prior"
        prior.mkdir()
        subprocess.run(
            ["/usr/bin/python3", BASE / "c37_inspect.py", prior], check=True, stdout=subprocess.DEVNULL
        )
        plots(prior, prior, "power", OLD / "power/power.kicad_pcb")
        report["unchanged_artwork"] = artwork(prior, out)
        card = c31_probes.draw(ROOT, REV, monitor=True)
        if save:
            (ROOT / "monitor.svg").write_text(card)
        assert card == (ROOT / "monitor.svg").read_text()
        return report, reconcile(out, save)


def panel(out):
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        subprocess.run(
            ["/usr/bin/python3", BASE / "c21_inspect.py", tmp], check=True, stdout=subprocess.DEVNULL
        )
        check(PANEL, "panel", panel_contract("panel"), tmp)
        shutil.copy(tmp / "panel-orientation.csv", out)
        report = plots(tmp, out, "panel", PANEL / "panel.kicad_pcb", factory_only=True)
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / "panel-schematic.pdf",
            PANEL / "panel.kicad_sch",
        )
        pose = index(out / "panel-orientation.csv", "ref")
        paste = c37_shop.artwork(out / "factory-163/panel-plots-REVIEW.zip", "P", pose)
        assert len(paste) == 163
        return report


def verify(out, save, spice):
    import c40_limits

    out.mkdir(parents=True)
    subprocess.run(["python3", ROOT / "screen.py", "--test"], check=True)
    power, shopping = boards(out, save)
    controller = panel(out)
    verify_c39.verify(out / "insert", False, False)
    # Only the pairing caption changes in this copy of the insert drawing.
    # Use the board that passed C39 parity, and recheck the exported pair.
    sch = (INSERT / "audio/insert.kicad_sch").read_text()
    assert sch.count("C37D S2 POWER") == 1
    export = out / "insert/insert.kicad_sch"
    export.write_text(sch.replace("C37D S2 POWER", "C40 S2 POWER"))
    with tempfile.TemporaryDirectory() as folder:
        a = Path(folder) / "audio"
        shutil.copytree(INSERT / "audio", a)
        shutil.copy(export, a)
        run(
            "kicad-cli",
            "pcb",
            "drc",
            "--schematic-parity",
            "--exit-code-violations",
            "-o",
            a / "parity.txt",
            a / "insert.kicad_pcb",
        )
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / "insert/insert-schematic.pdf",
            a / "insert.kicad_sch",
        )
    audio = json.loads((out / "insert/checks.json").read_text())
    assert audio["shopping"]["estimated_diy_nzd_including_gst"] == shopping["estimated_diy_nzd_including_gst"]
    result = dict(
        status="HOLD for overload, retained power, thermal, relay, assembly and audio evidence.",
        power=power,
        panel=controller,
        insert=audio["shopping"],
        shopping=shopping,
        limits=c40_limits.check(),
        faults=c40_fault.verify(spice, save),
    )
    report = json.dumps(result, indent=2) + "\n"
    if save:
        (ROOT / "checks.json").write_text(report)
    assert report == (ROOT / "checks.json").read_text()
    (out / "checks.json").write_text(report)
    return result["status"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", required=True, type=Path)
    p.add_argument("--save", action="store_true")
    p.add_argument("--spice", action="store_true")
    p.add_argument("--archive", type=Path, help="New review ZIP to create after verification")
    a = p.parse_args()
    if a.archive and (a.archive.exists() or not a.archive.parent.is_dir()):
        p.error("Choose a new archive path in an existing directory")
    if not __debug__:
        p.error("Enable assertions")
    print(verify(a.review, a.save, a.spice))
    if a.archive:
        from c40_package import package

        package(a.review.resolve(), a.archive)
        print("Checked review archive", a.archive)
