"""Verify the C42 line receiver with the C40 S2 supply and C21 panel."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import c37_shop
import c41_design
import c42_design as design
import c42_loss
import c42_signal
import verify_c38
import verify_c40
from c11_costs import TAX, D, cents
from c37_shop import index, table
from c42_design import AUDIO, BASE, ROOT
from verify_c10 import rows
from verify_c12 import plots as generate_plots
from verify_c33 import artwork


def shopping(out, save):
    pose = index(out / "insert-orientation.csv", "ref")
    paste = c37_shop.artwork(
        out / "insert-plots-REVIEW.zip", "A", pose, layout=("insert", 100, 100, -100, 144, 122, 335)
    )
    parts = index(AUDIO / "bom.csv", "Reference")
    assert pose.keys() == parts.keys()

    assert parts["U28"]["Source"] == design.SHEET
    assert parts["U28"]["Part_or_value"] == design.MPN
    assert "R542" not in parts
    lots = rows(BASE / "c41/insert-bom.csv")
    by_code = {r["supplier_code"]: r for r in lots}
    by_code["C398355"].update(
        supplier_code=design.SKU, mpn=design.MPN, maker="Analog Devices", source=design.URL
    )
    by_code["C22775"].update(qty_per_board="2", refs="R417 R437")
    by_code[c41_design.SKU].update(qty_per_board="2", refs="R412 R432")
    placement = verify_c38.positions(pose, paste, parts, lots, "C42")
    prev = index(BASE / "c39/insert-positions.csv", "ref")
    assert len(placement) == len(prev)
    for row in placement:
        r = row["ref"]
        prev_row = prev[r]
        assert dict(row, revision="C39", mpn=prev_row["mpn"]) == prev_row
        assert (row["mpn"] != prev_row["mpn"]) == (r in design.CHANGES)
    manual = rows(BASE / "c40/non-smt.csv")
    assert {r["ref"] for r in manual if r["board"] == "A"} == parts.keys() - paste.keys()
    for row in manual:
        if row["board"] == "A":
            row.update(revision="C42", note=parts[row["ref"]]["Note"])
    orders = rows(BASE / "c41/orders.csv")
    (pcb,) = [r for r in orders if r["order"].startswith("C41 100 x 100 mm")]
    pcb["order"] = pcb["order"].replace("C41 ", "C42 ")
    paid = {t: r for r in orders for t in r["placements"].split()}
    assert paid["A.U28"]["nzd_incl_gst"] == "1.23"
    cost = cents(D("9.29") * TAX)
    paid["A.U28"].update(
        order=design.MPN,
        paid_qty=1,
        currency="NZD",
        unit=cost,
        basis="list",
        nzd_incl_gst=cost,
        source=design.URL,
    )
    paid["A.R542"]["placements"] = "A.R412 A.R432"
    paid["A.R412"]["placements"] = "A.R417 A.R437 W.R16"
    mapping = {t: r for r in orders for t in r["placements"].split()}
    refs = [tag for r in orders for tag in r["placements"].split()]
    assert len(mapping) == len(refs) == 444
    assert {r[2:] for r in refs if r.startswith("A.")} == parts.keys()
    for ref in design.CHANGES | {"R417", "R437"}:
        order = mapping["A." + ref]
        assert order["order"] == next(r["mpn"] for r in placement if r["ref"] == ref)
        assert int(order["paid_qty"]) >= len(order["placements"].split())
    shared = rows(BASE / "c40/shared-lots.csv")
    for row in shared:
        if row["supplier_code"] == "C22775":
            row.update(insert_refs="A.R417 A.R437", installed="3", extras="97")
        both = (row["insert_refs"] + " " + row["power_refs"]).split()
        order = mapping[both[0]]
        assert set(order["placements"].split()) == set(both)
        assert int(row["installed"]) == len(both) == int(order["paid_qty"]) - int(row["extras"])
    table(ROOT / "shared-lots.csv", shared, save)
    total = sum(D(r["nzd_incl_gst"]) for r in orders)
    assert total == D("901.99")
    for name, records in [
        ("orders", orders),
        ("non-smt", manual),
        ("insert-bom", lots),
        ("insert-positions", placement),
    ]:
        table(ROOT / (name + ".csv"), records, save)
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
        report, feedback, plots, pins = verify_c38.audit_insert(insert, Path(folder), design, save)

    assert [
        pins["U28"][str(i)] for i in range(1, 9)
    ] == "BUF_L PAD_L VREF_2V5 GND VREF_2V5 PAD_R BUF_R +5V".split()
    with tempfile.TemporaryDirectory() as folder:
        prior = Path(folder)
        subprocess.run(
            ["/usr/bin/python3", BASE / "c39_inspect.py", prior], check=True, stdout=subprocess.DEVNULL
        )
        generate_plots(prior, prior, "insert", BASE / "c39/audio/insert.kicad_pcb", insert_layers=2)
        report["matching_C39_artwork"] = artwork(prior, insert, "insert")
    cost = shopping(insert, save)
    signal = c42_signal.study(save)
    loss = c42_loss.check(spice, save)
    for src in ("c39/bench.py", "c39/relays.svg"):
        target = ROOT / Path(src).name
        data = (BASE / src).read_text().replace("C39", "C42")
        if save:
            target.write_text(data)
        assert target.read_text() == data
    for script in (ROOT / "bench.py", ROOT / "capture.py", BASE / "c40/screen.py"):
        subprocess.run(["python3", script, "--test"], check=True)
    power, old = verify_c40.boards(out, False)
    panel = verify_c40.panel(out)
    assert old["estimated_diy_nzd_including_gst"] == "892.11"
    result = dict(
        status="HOLD for partial power, relay, thermal, overload, mechanical and audio evidence.",
        signal=signal,
        loss=loss,
        budget=c42_loss.budget(),
        shopping=cost,
        insert=report,
        plots=plots,
        feedback=feedback,
        power=power,
        panel=panel,
    )
    report = json.dumps(result, indent=2) + "\n"
    if save:
        (ROOT / "checks.json").write_text(report)
    assert (ROOT / "checks.json").read_text() == report
    (out / "checks.json").write_text(report)
    return result["status"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", required=True, type=Path)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--save", action="store_true")
    p.add_argument("--archive", type=Path)
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.archive and (a.archive.exists() or not a.archive.parent.is_dir()):
        p.error("Choose a new archive path in an existing directory")
    print(verify(a.review, a.save, a.spice))
    if a.archive:
        from c41_package import package

        package(a.review.resolve(), a.archive, rev="c42")
