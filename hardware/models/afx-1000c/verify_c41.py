"""Verify the C41 reference branch with the C40 S2 supply and C21 panel."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import c37_shop
import c41_design as design
import c41_reference
import verify_c38
import verify_c40
from c11_costs import FX, TAX, D, cents
from c37_shop import index, table
from c41_design import AUDIO, BASE, ROOT
from verify_c10 import rows


def shopping(out, save):
    pose = index(out / "insert-orientation.csv", "ref")
    paste = c37_shop.artwork(
        out / "insert-plots-REVIEW.zip", "A", pose, layout=("insert", 100, 100, -100, 145, 123, 337)
    )
    parts = index(AUDIO / "bom.csv", "Reference")
    assert pose.keys() == parts.keys()
    p = parts["R542"]
    assert p["Source"] == design.URL and p["Part_or_value"] == "470 1%"
    lots = rows(BASE / "c39/insert-bom.csv")
    assert not any(lot["supplier_code"] == design.SKU for lot in lots)
    lots.append(
        dict(
            board="A",
            revision="C41",
            maker="UNI-ROYAL",
            mpn=design.MPN,
            supplier_code=design.SKU,
            footprint=p["Footprint"],
            qty_per_board="1",
            refs="R542",
            source=design.URL,
        )
    )
    placement = verify_c38.positions(pose, paste, parts, lots, "C41")
    assert [dict(r, revision="C39") for r in placement if r["ref"] != "R542"] == rows(
        BASE / "c39/insert-positions.csv"
    )
    manual = rows(BASE / "c40/non-smt.csv")
    assert {r["ref"] for r in manual if r["board"] == "A"} == parts.keys() - paste.keys()
    for r in manual:
        if r["board"] == "A":
            r.update(revision="C41", note=parts[r["ref"]]["Note"])
            assert r["pad_x_mm"] == pose[r["ref"]]["pad_x"] and r["pad_y_mm"] == pose[r["ref"]]["pad_y"]
    orders = rows(BASE / "c40/orders.csv")
    (pcb,) = [r for r in orders if r["order"].startswith("C39 100 x 100 mm")]
    pcb["order"] = pcb["order"].replace("C39 ", "C41 ")
    cost = cents(D("0.0020") * 100 * FX * TAX)
    orders.append(
        dict(
            group="Audio",
            order=design.MPN,
            paid_qty=100,
            currency="USD",
            unit="0.0020",
            basis="list",
            nzd_incl_gst=cost,
            source=design.URL,
            placements="A.R542",
        )
    )
    refs = [tag for r in orders for tag in r["placements"].split()]
    assert len(set(refs)) == len(refs) == 445
    assert {r[2:] for r in refs if r.startswith("A.")} == parts.keys()
    total = sum(D(r["nzd_incl_gst"]) for r in orders)
    assert total == D("892.54")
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
    for name, expected in {
        "BIAS_IN": {"U28.3", "U28.5", "R542.2"},
        "VREF_2V5": {"C502.1", "C503.1", "R500.2", "R60.1", "R542.1"},
    }.items():
        assert {ref + "." + n for ref, p in pins.items() for n, v in p.items() if v == name} == expected
    cost = shopping(insert, save)
    reference = c41_reference.check(spice, save)
    for src in ("c39/bench.py", "c39/relays.svg"):
        target = ROOT / Path(src).name
        data = (BASE / src).read_text().replace("C39", "C41")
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
        reference=reference,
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

        package(a.review.resolve(), a.archive)
