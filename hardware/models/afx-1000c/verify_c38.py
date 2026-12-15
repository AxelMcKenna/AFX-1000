"""Check the C38 insert as an evaluation variant. Keep C37D S2 and C21 unchanged."""

import argparse
import json
import shutil
import subprocess
import tempfile
from decimal import Decimal
from pathlib import Path

import c34_feedback
import c37_shop
import c38_dc
import c38_design
import c38_pulse
from c37_shop import index, natural, table
from c38_design import AUDIO, BASE, ROOT
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import plots, run

OLD = BASE / "c37"
MPN = "LTC4411ES5#TRPBF"
SOURCE = (
    "https://nz.element14.com/analog-devices/ltc4411es5-trpbf/ideal-diode-controller-40-to-125deg/dp/4026045"
)


def positions(pose, paste, parts, lots, revision):
    mpns = {}
    for lot in lots:
        lot["revision"] = revision
        refs = lot["refs"].split()
        assert len(refs) == int(lot["qty_per_board"])
        for ref in refs:
            assert ref not in mpns and lot["footprint"] == parts[ref]["Footprint"]
            mpns[ref] = lot["mpn"]
    assert mpns.keys() == paste.keys()
    placement = []
    for ref in sorted(paste, key=natural):
        r = pose[ref]
        placement.append(
            dict(
                board="A",
                revision=revision,
                ref=ref,
                mpn=mpns[ref],
                side="Top",
                origin_x_mm=r["origin_x"],
                origin_y_mm=r["origin_y"],
                kicad_deg=r["rotation"],
                marked_pad=r["marked_pad"],
                pad_x_mm=r["pad_x"],
                pad_y_mm=r["pad_y"],
                paste_flashes=str(len(paste[ref])),
            )
        )
    return placement


def shopping(out, save):
    prior = OLD / "shop"
    pose = index(out / "insert-orientation.csv", "ref")
    paste = c37_shop.artwork(
        out / "insert-plots-REVIEW.zip", "A", pose, layout=("insert", 100, 100, -100, 142, 120, 331)
    )
    parts = index(AUDIO / "bom.csv", "Reference")
    assert pose.keys() == parts.keys()
    lots = rows(prior / "insert-bom.csv")
    capacitor = index(OLD / "sourcing.csv", "sku")["C76651"]
    assert capacitor["model"] == "C2012X7R1V475KT000E" and capacitor["value"] == "4.7uF"
    assert capacitor["placements"] == "W.C2 W.C4" and int(capacitor["buy_qty"]) >= 3
    assert parts["U39"]["Part_or_value"] == MPN and parts["C504"]["Part_or_value"] == "4.7uF X7R 35V"
    for ref, maker, mpn, code, url in [
        ("C504", capacitor["maker"], capacitor["model"], "C76651", capacitor["url"]),
        ("U39", "Analog Devices", MPN, "4026045", SOURCE),
    ]:
        lots.append(
            dict(
                board="A",
                revision="C38",
                maker=maker,
                mpn=mpn,
                supplier_code=code,
                footprint=parts[ref]["Footprint"],
                qty_per_board="1",
                refs=ref,
                source=url,
            )
        )
    placement = positions(pose, paste, parts, lots, "C38")
    assert [dict(r, revision="C37") for r in placement if r["ref"] not in {"U39", "C504"}] == rows(
        prior / "insert-positions.csv"
    )
    manual = [r for r in rows(prior / "non-smt.csv") if r["board"] == "A"]
    assert {r["ref"] for r in manual} == parts.keys() - paste.keys()
    for r in manual:
        r.update(revision="C38", note=parts[r["ref"]]["Note"])
        assert r["pad_x_mm"] == pose[r["ref"]]["pad_x"] and r["pad_y_mm"] == pose[r["ref"]]["pad_y"]
    orders = rows(OLD / "orders.csv")
    (board,) = [r for r in orders if r["order"].startswith("C37 100 x 100 mm")]
    board["order"] = board["order"].replace("C37 ", "C38 ")
    (shared,) = [r for r in orders if r["placements"] == "W.C2 W.C4"]
    shared["placements"] += " A.C504"
    assert any(r["placements"] == "W.J1" and "element14.com" in r["source"] for r in orders)
    base = sum(Decimal(r["nzd_incl_gst"]) for r in orders)
    assert base == Decimal("861.08")
    price = (Decimal("11.18") * Decimal("1.15")).quantize(Decimal("0.01"))
    orders.append(
        dict(
            group="Audio",
            order=MPN,
            paid_qty=1,
            currency="NZD",
            unit=price,
            basis="list",
            nzd_incl_gst=price,
            source=SOURCE,
            placements="A.U39",
        )
    )
    refs = [ref for row in orders for ref in row["placements"].split()]
    assert len(refs) == len(set(refs)) == 442 and {r[2:] for r in refs if r.startswith("A.")} == parts.keys()
    for name, records in [
        ("insert-positions", placement),
        ("insert-bom", lots),
        ("non-smt", manual),
        ("orders", orders),
    ]:
        table(ROOT / (name + ".csv"), records, save)
    return dict(
        placements=len(placement),
        flashes=sum(map(len, paste.values())),
        manual=len(manual),
        shared_cap="C76651",
        diode_nzd=str(price),
        estimated_diy_nzd_including_gst=str(base + price),
    )


def limits():
    # Hold the original effective load and charge limits across both nodes.
    src = json.loads((OLD / "checks.json").read_text())["supply"]
    running = src["allocation"]["total_with_25mA"] + 0.5
    assert running < 125
    available = src["insert_margin_mV"]["290"]
    # Provisional allowances, not guaranteed diode limits at 5 V.
    remaining = available - 50 - 10
    assert remaining > 0 and available < 80
    catalogue = 100 * 1.2 + 0.1 * 1.1 * 3 + 4.7 * 1.1
    assert 125 < catalogue < 126
    switch_ms = (125 + 0.12) * 5.17 / (362 - 125.03)
    assert switch_ms < 3
    return dict(
        allocated_mA=round(running, 4),
        assumed_u39_mA=0.5,
        assumed_diode_mV=50,
        assumed_copper_mV=10,
        remaining_mV=round(remaining, 4),
        catalogue_max_uF=round(catalogue, 3),
        total_effective_limit_uF=125,
        ideal_switch_ms=round(switch_ms, 5),
    )


def audit_insert(out, tmp, design, save, *, entry=()):
    parts, pins = check(design.AUDIO, "insert", design.contract(), tmp)
    assert pins["U39"] == {
        "1": "FUSED5",
        "2": "GND",
        "3": "GND",
        "4": "unconnected-(U39-STAT-Pad4)",
        "5": "+5V",
    }
    assert {ref + "." + n for ref, p in pins.items() for n, net in p.items() if net == "FUSED5"} == {
        "U39.1",
        "F1.2",
        "C504.1",
        *entry,
    }
    assert pins["F1"] == {"1": "VIN5", "2": "FUSED5"} and pins["C504"]["2"] == "GND"
    feedback = c34_feedback.check(parts, pins, h1=True)
    cmd = ["/usr/bin/python3", BASE / (design.ROOT.name + "_inspect.py"), tmp]
    report = json.loads(subprocess.check_output(cmd + (["--save"] if save else [])))
    shutil.copy(tmp / "insert-orientation.csv", out)
    artwork = plots(tmp, out, "insert", design.AUDIO / "insert.kicad_pcb", insert_layers=2)
    run(
        "kicad-cli",
        "sch",
        "export",
        "pdf",
        "-o",
        out / "insert-schematic.pdf",
        design.AUDIO / "insert.kicad_sch",
    )
    for test in ["drc", "erc"]:
        r = json.loads((tmp / test).read_text())
        for k in ("violations", "unconnected_items", "schematic_parity"):
            assert not r.get(k), k
    return report, feedback, artwork, pins


def verify(out, save, spice, mesh=False):
    subprocess.run(["python3", ROOT / "pickup.py", "--test"], check=True)
    subprocess.run(["python3", ROOT / "ranges.py", "--test"], check=True)
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        report, feedback, artwork, pins = audit_insert(out, tmp, c38_design, save)
        result = dict(
            status="HOLD. C38 insert evaluation only. Unverified turn-off and restart.",
            insert=report,
            feedback=feedback,
            plots=artwork,
            shopping=shopping(out, save),
            limits=limits(),
            loaded_dc=c38_dc.study(mesh),
            pulse=c38_pulse.check(spice),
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
    p.add_argument("--save", action="store_true")
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    print(verify(a.review, a.save, a.spice, a.mesh))
