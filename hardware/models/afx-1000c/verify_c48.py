"""Rebuild a C48B engineering set, retaining C47B audio and C45B S2 power."""

import argparse
import json
import shutil
import subprocess
import tempfile
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

import c37_shop
import c46_drills
import c48_card
import c48_cost
import c48_dc
import c48_foil
import c48_keys
import c48_loss_card
import c48_power
import c48_rotary
import c48_source
import c48_supply_card
import c48_trial
import c48_wave
import verify_c47
import verify_c47_fit
from c48 import fab
from c48_design import BASE, PANEL, PART, ROOT, build, contract
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import plots, run


def author(path, text, save):
    if save:
        path.write_text(text)
    assert path.read_text() == text, path


def purchasing(save, index):
    old = BASE / "c47"
    orders = rows(old / "orders.csv")
    (can,) = [r for r in orders if r["order"].startswith(PART)]
    assert not can["placements"] and can["paid_qty"] == "5"
    can.update(order=PART, placements="P.C26")
    (pcb,) = [r for r in orders if r["order"].startswith("C21 326")]
    pcb["order"] = pcb["order"].replace("C21", "C48B")
    (service,) = [r for r in orders if r["group"] == "Board service"]
    service["order"] = "Owner reflow and inspection or quoted service per c48/service.md"
    for row in orders:
        if row["order"] == "Combined international and domestic delivery":
            row["order"] = "Base freight allowance excluding Mouser, element14 and TI"
        if row["order"] == "element14 NZ standard delivery for W.J1":
            row["order"] = "element14 NZ parcel for W.J1 and insert parts"
    assigned = [part for r in orders for part in r["placements"].split() if part.startswith("P.")]
    assert sorted(assigned) == sorted("P." + item["ref"] for item in contract())
    total = sum(Decimal(r["nzd_incl_gst"]) for r in orders)
    assert total == Decimal("873.85")
    c37_shop.table(ROOT / "orders.csv", orders, save)
    c48_cost.compare(save)
    hand = rows(old / "non-smt.csv")
    factory = {r["Designator"] for r in rows(PANEL / "positions.csv")}
    for item in contract():
        ref = item["ref"]
        if ref in factory or ref.startswith("E") or ref == "C26":
            continue
        r = index[ref]
        note = item.get("note", "")
        if ref == "A1":
            note = "Two 1x20 sockets on rear. Confirm module orientation and insertion clearance."
        elif ref.startswith("J"):
            note = "Rear XH header. Check latch direction and wire clearance before soldering."
        elif ref.startswith("DS"):
            note = "Check pin 1, digit alignment and trimmed lead clearance at C26."
        elif ref.startswith("P"):
            note = "Terminal row left. Check snap tabs, flat, skirt gap and pointer at half travel."
        hand.append(
            dict(
                board="P",
                revision="C48B",
                ref=ref,
                operation="Owner",
                side=r["side"],
                marked_pad=r["marked_pad"],
                pad_x_mm=r["pad_x"],
                pad_y_mm=r["pad_y"],
                item=item["part"],
                note=note,
            )
        )
    assert len(hand) == 46
    hand.append(
        dict(
            board="P",
            revision="C48B",
            ref="C26",
            operation="Owner",
            side="B.Cu",
            marked_pad="1",
            pad_x_mm="143.9",
            pad_y_mm="113.6",
            item=PART,
            note="After SMT. Rounded square positive to J4.3. Stripe to round pad at J4.4 net. No inline part.",
        )
    )
    c37_shop.table(ROOT / "non-smt.csv", hand, save)
    for name in ("wiring.html", "harness.html"):
        text = (
            (old / "mechanical" / name)
            .read_text()
            .replace("C47B", "C48B")
            .replace(
                "Test before fitting the P.J4 capacitor.", "No wire taps. Fit C26 on the C48B panel only."
            )
            .replace(
                "Insulate and secure the 470 µF 16 V capacitor after loose tests beside P.J4 at pin 3 (+) and pin 4 (−).",
                "Fit C26 on the back of P. No capacitor or splices on the cable.",
            )
        )
        assert "P.J4 capacitor" not in text and "C26" in text
        author(ROOT / name, text, save)
    return str(total)


def verify(parent, out, save=False, mesh=False):
    prior = BASE / "c47"
    assert (parent / "checks.json").read_bytes() == (prior / "checks.json").read_bytes()
    out.mkdir(parents=True)
    for path in ("power-plots-REVIEW.zip", "power-schematic.pdf", "power-orientation.csv"):
        shutil.copy(parent / path, out)
    shutil.copytree(parent / "insert", out / "insert")
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        rebuilt = temp / "controller"
        build(rebuilt)
        for p in rebuilt.rglob("*"):
            if p.is_file() and p.suffix != ".kicad_prl":
                assert p.read_bytes() == (PANEL / p.relative_to(rebuilt)).read_bytes(), p.name
        check(rebuilt, "panel", contract(), temp)
        panel = json.loads(
            subprocess.check_output(
                ["/usr/bin/python3", BASE / "c48_inspect.py", out, *(["--save"] if save else [])]
            )
        )
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / "panel-schematic.pdf",
            rebuilt / "panel.kicad_sch",
        )
        # Keep C47B routing and components. Only change the controller pairing caption.
        paired = temp / "audio"
        shutil.copytree(prior / "audio", paired)
        sch = paired / "insert.kicad_sch"
        assert sch.read_text().count("C21 PANEL") == 1
        sch.write_text(sch.read_text().replace("C21 PANEL", "C48B PANEL"))
        author(ROOT / "insert.kicad_sch", sch.read_text(), save)
        check(paired, "insert", json.loads((prior / "audio/components.json").read_text()), temp)
        run("kicad-cli", "sch", "export", "pdf", "-o", out / "insert/insert-schematic.pdf", sch)
        # The rotated pad centre is rounded to 3 decimals in Excellon.
        drill = {(141.425, 111.125): (141.425126, 111.125126)}
        art = plots(temp, out, "panel", rebuilt / "panel.kicad_pcb", factory_only=True, drill_grid=drill)
        assert art["round_plated"] == 1029
        index = c37_shop.index(out / "panel-orientation.csv", "ref")
        packet = out / "factory-163/panel-plots-REVIEW.zip"
        paste = c37_shop.artwork(packet, "P", index, layout=("panel", 326, 149, 0, 194, 163, 568))
        assert "C26" not in paste and len(paste) == 163
        with ZipFile(packet) as z, ZipFile(parent / "factory-163" / packet.name) as old:
            before = c37_shop.flashes(old.read("panel-F_Paste.gbr").decode(), "C")
            after = c37_shop.flashes(z.read("panel-F_Paste.gbr").decode(), "C")
            assert {r for r in before if before[r] != after[r]} == {f"S{i}" for i in range(1, 30)}
            for i in range(1, 30):
                ref = f"S{i}"
                origin = round(float(index[ref]["origin_x"]) * 1e6)
                assert sorted(after[ref]) == sorted(
                    (x + (500000 if x > origin else -500000), y) for x, y in before[ref]
                )
            hits = z.read("panel-PTH.drl").decode().splitlines()
            for point in ("X141.425Y111.125", "X143.9Y113.6"):
                assert hits.count(point) == 1
                tool = next(line for line in reversed(hits[: hits.index(point)]) if line.startswith("T"))
                assert any(line.startswith(tool + "C") and float(line.split("C")[1]) == 0.8 for line in hits)
    author(ROOT / "polarity.svg", c48_card.drawing(), save)
    report = dict(
        status="Engineering hold. No orders, fabrication, firmware or powered use.",
        panel=panel,
        artwork=art,
        mounts=c46_drills.check(out),
        estimated_NZD=purchasing(save, index),
        fabrication=fab.analyse(out),
        dc=c48_dc.check(save, mesh),
        display_power=c48_power.check(save),
        input_supply=c48_source.check(save),
        trial=c48_trial.check(parent / "C47B-TRIAL.zip", out / "trial/stl", save),
    )
    author(ROOT / "supply.svg", c48_supply_card.drawing(report["input_supply"]), save)
    author(ROOT / "power.svg", c48_wave.drawing(), save)
    author(ROOT / "foil.svg", c48_foil.drawing(out, report["fabrication"]), save)
    author(ROOT / "loss.svg", c48_loss_card.drawing(), save)
    author(ROOT / "rotary.svg", c48_rotary.drawing(), save)
    author(ROOT / "keys.svg", c48_keys.drawing(), save)
    subprocess.run(["python3", "-I", ROOT / "loss_test.py", "--test"], check=True)
    subprocess.run(["python3", "-I", ROOT / "adapter.py", "--test"], check=True)
    text = json.dumps(report, indent=2) + "\n"
    author(ROOT / "checks.json", text, save)
    (out / "checks.json").write_text(text)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", required=True, type=Path)
    p.add_argument("--archive", type=Path)
    p.add_argument("--mesh", action="store_true")
    p.add_argument("--save", action="store_true")
    args = p.parse_args()
    if not __debug__ or args.review.exists() or (args.archive and args.archive.exists()):
        p.error("Use new output names with assertions enabled")
    with tempfile.TemporaryDirectory() as stage:
        parent = Path(stage) / "baseline"
        verify_c47.verify(parent, False, args.mesh)
        verify_c47_fit.verify(parent / "C47B-TRIAL.zip")
        print(verify(parent, args.review.resolve(), args.save, args.mesh))
    if args.archive:
        from c48_package import assemble

        assemble(args.review.resolve(), args.archive.resolve())
