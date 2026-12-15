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
from c40_design import BASE, ROOT
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import plots, run
from verify_c33 import artwork

OLD = BASE / "c37"
INSERT = BASE / "c39"
PANEL = BASE / "c21/controller"
REV = "C40 S2"
MOVE = {"R40": "R36", "R41": "R21", "R42": "R21"}


def reconcile(
    out,
    save,
    *,
    root=ROOT,
    insert=INSERT,
    revision=REV,
    move=MOVE,
    prior="C37D S2",
    cost="892.11",
    tag_count=444,
    manual_count=22,
):
    pose = index(out / "power-orientation.csv", "ref")
    paste = c37_shop.artwork(out / "power-plots-REVIEW.zip", "W", pose)
    parts = index(root / "power" / "bom.csv", "Reference")
    service = index(root / "service.csv", "ref")
    assert pose.keys() == parts.keys() and service.keys() == paste.keys()
    old = OLD / "shop"
    lots = rows(old / "power-bom.csv")
    sources = {r: lot for lot in lots for r in lot["refs"].split()}
    assert sources.keys() == paste.keys()
    orders = rows(insert / "orders.csv")
    owner = [dict(r, revision=revision) for r in rows(old / "non-smt.csv") if r["board"] == "W"]
    assert {r["ref"] for r in owner} == pose.keys() - paste.keys()
    for ref in pose:
        assert pose[ref]["value"] == parts[ref]["Part_or_value"]
    (board,) = [r for r in orders if r["order"].startswith(prior + " 94")]
    board["order"] = board["order"].replace(prior, revision)
    # The previous insert may already be paired with a later W. Derive the
    # target SMT lots from C37D and reconcile the actual paid tags separately.
    for ref, source in move.items():
        assert sources[ref]["refs"] == ref
        lots.remove(sources[ref])
        lot = sources[source]
        lot["refs"] += " " + ref
        lot["qty_per_board"] = str(len(lot["refs"].split()))
    for ref in ("R40", "R41", "R42"):
        tag = "W." + ref
        (previous,) = [r for r in orders if tag in r["placements"].split()]
        target = sources[move.get(ref, ref)]["mpn"]
        if previous["order"] != target:
            previous["placements"] = " ".join(t for t in previous["placements"].split() if t != tag)
            (new,) = [r for r in orders if r["order"] == target]
            new["placements"] += " " + tag
            assert len(new["placements"].split()) <= int(new["paid_qty"])
    for lot in lots:
        lot["revision"] = revision
        assert len(lot["refs"].split()) == int(lot["qty_per_board"])
    assigned = {r: lot for lot in lots for r in lot["refs"].split()}
    assert assigned.keys() == paste.keys() and sum(int(l["qty_per_board"]) for l in lots) == 100
    positions = rows(old / "power-positions.csv")
    assert len(positions) == 100 and {r["ref"] for r in positions} == paste.keys()
    for r in positions:
        ref = r["ref"]
        r.update(revision=revision, mpn=assigned[ref]["mpn"])
        t = pose[ref]
        assert r["side"] == "Top" and t["side"] == "F.Cu"
        assert r["marked_pad"] == t["marked_pad"] and r["kicad_deg"] == t["rotation"]
        assert int(r["paste_flashes"]) == len(paste[ref])
        assert all(r[col + "_mm"] == t[col] for col in ("origin_x", "origin_y", "pad_x", "pad_y"))
        assert assigned[ref]["footprint"] == parts[ref]["Footprint"]
    tags = [tag for r in orders for tag in r["placements"].split()]
    assert len(set(tags)) == len(tags) == tag_count
    assert {t[2:] for t in tags if t.startswith("W.")} >= parts.keys()
    by_ref = {t: r for r in orders for t in r["placements"].split()}
    for ref in assigned:
        assert by_ref["W." + ref]["order"] == assigned[ref]["mpn"]
    # Reconcile common SMT lots from both current boards.
    shared = []
    known = [r for r in rows(insert / "insert-bom.csv") if r["supplier_code"]]
    known_lots = {r["supplier_code"]: r for r in known}
    assert len(known) == len(known_lots)
    basket = index(OLD / "sourcing.csv", "sku")
    for lot in lots:
        code = lot["supplier_code"]
        if code not in known_lots:
            continue
        a = known_lots[code]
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
    assert total == Decimal(cost)
    audio_manual = [r for r in rows(insert / "non-smt.csv") if r["board"] == "A"]
    for row in audio_manual:
        if row["ref"] == "K1":
            assert prior in row["note"]
            row["note"] = row["note"].replace(prior, revision)
    assert len(audio_manual) == manual_count
    for name, data in (
        ("power-bom", lots),
        ("power-positions", positions),
        ("non-smt", owner + audio_manual),
        ("orders", orders),
        ("shared-lots", shared),
    ):
        table(root / (name + ".csv"), data, save)
    return dict(
        placements=len(positions),
        manual=len(owner),
        flashes=sum(map(len, paste.values())),
        power_lots=len(lots),
        shared_lots=len(shared),
        estimated_diy_nzd_including_gst=str(total),
    )


def boards(out, save, *, design=d, revision=REV, shopping=reconcile):
    power = design.POWER
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        cmd = ["/usr/bin/python3", BASE / (design.ROOT.name + "_inspect.py"), tmp]
        report = json.loads(subprocess.check_output(cmd + (["--save"] if save else [])))
        check(power, "power", design.contract(), tmp)
        for test in ("erc", "drc"):
            r = json.loads((tmp / test).read_text())
            assert all(not r.get(k) for k in ("violations", "unconnected_items", "schematic_parity"))
        shutil.copy(tmp / "power-orientation.csv", out)
        report["plots"] = plots(tmp, out, "power", power / "power.kicad_pcb")
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / "power-schematic.pdf",
            power / "power.kicad_sch",
        )
        prior = tmp / "prior"
        prior.mkdir()
        subprocess.run(
            ["/usr/bin/python3", BASE / "c37_inspect.py", prior], check=True, stdout=subprocess.DEVNULL
        )
        plots(prior, prior, "power", OLD / "power/power.kicad_pcb")
        report["unchanged_artwork"] = artwork(prior, out)
        card = c31_probes.draw(design.ROOT, revision, monitor=True)
        if save:
            (design.ROOT / "monitor.svg").write_text(card)
        assert card == (design.ROOT / "monitor.svg").read_text()
        return report, shopping(out, save)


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
    pair(out, INSERT, "C37D S2", REV)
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


def pair(out, insert, prior, revision):
    # Only the pairing caption changes in this copy of the insert drawing.
    # Use the board that passed parity, and recheck the exported pair.
    sch = (insert / "audio/insert.kicad_sch").read_text()
    assert sch.count(prior + " POWER") == 1
    export = out / "insert/insert.kicad_sch"
    export.write_text(sch.replace(prior + " POWER", revision + " POWER"))
    with tempfile.TemporaryDirectory() as folder:
        a = Path(folder) / "audio"
        shutil.copytree(insert / "audio", a)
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
