"""Generate and reconcile a C39 evaluation insert with the C38 baseline."""

import argparse
import json
import subprocess
import tempfile
from decimal import Decimal
from pathlib import Path

import c37_shop
import c39_dc
import c39_design as design
import verify_c38
from c37_shop import index, table
from c39_design import AUDIO, BALLAST, BASE, RELAY, ROOT, TE, VISHAY
from verify_c10 import rows

OLD = BASE / "c38"


def shopping(out, save):
    pose = index(out / "insert-orientation.csv", "ref")
    paste = c37_shop.artwork(
        out / "insert-plots-REVIEW.zip", "A", pose, layout=("insert", 100, 100, -100, 144, 122, 335)
    )
    parts = index(AUDIO / "bom.csv", "Reference")
    assert pose.keys() == parts.keys()
    lots = rows(OLD / "insert-bom.csv")
    (former,) = [r for r in lots if r["refs"] == "K2 K3"]
    assert former["supplier_code"] == "C231389"
    lots.remove(former)
    orders = rows(OLD / "orders.csv")
    (board,) = [r for r in orders if r["order"].startswith("C38 100 x 100 mm")]
    board["order"] = board["order"].replace("C38 ", "C39 ")
    (old,) = [r for r in orders if r["placements"] == "A.K2 A.K3"]
    assert old["nzd_incl_gst"] == "6.58"
    orders.remove(old)
    for refs, mpn, maker, url, qty, ex in [
        ("K2 K3", RELAY, "TE Connectivity", TE, 2, "9.730"),
        ("R540 R541", BALLAST, "Vishay", VISHAY, 10, "0.206"),
    ]:
        for ref in refs.split():
            assert parts[ref]["Source"] == url
            assert parts[ref]["Part_or_value"] == (RELAY if mpn == RELAY else "82 1% 0.75W")
        lots.append(
            dict(
                board="A",
                revision="C39",
                maker=maker,
                mpn=mpn,
                supplier_code=url.split("/")[-1],
                footprint=parts[ref]["Footprint"],
                qty_per_board="2",
                refs=refs,
                source=url,
            )
        )
        price = Decimal(ex) * Decimal("1.15")
        orders.append(
            dict(
                group="Audio",
                order=mpn,
                paid_qty=qty,
                currency="NZD",
                unit=price,
                basis="list",
                nzd_incl_gst=(price * qty).quantize(Decimal("0.01")),
                source=url,
                placements=" ".join("A." + r for r in refs.split()),
            )
        )
    refs = [r for row in orders for r in row["placements"].split()]
    assert (
        len(refs) == len(set(refs)) == 444 and {r[2:] for r in refs if r.startswith("A.")} == parts.keys()
    )
    total = sum(Decimal(r["nzd_incl_gst"]) for r in orders)
    assert total == Decimal("892.11")
    placement = verify_c38.positions(pose, paste, parts, lots, "C39")
    assert [dict(r, revision="C38") for r in placement if r["ref"] not in {"K2", "K3", "R540", "R541"}] == [
        r for r in rows(OLD / "insert-positions.csv") if r["ref"] not in {"K2", "K3"}
    ]
    manual = rows(OLD / "non-smt.csv")
    assert {r["ref"] for r in manual} == parts.keys() - paste.keys()
    for r in manual:
        r.update(revision="C39", note=parts[r["ref"]]["Note"])
        assert r["pad_x_mm"] == pose[r["ref"]]["pad_x"] and r["pad_y_mm"] == pose[r["ref"]]["pad_y"]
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
        estimated_diy_nzd_including_gst=str(total),
    )


def verify(out, save, mesh):
    subprocess.run(["python3", ROOT / "bench.py", "--test"], check=True)
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as folder:
        report, feedback, artwork, pins = verify_c38.audit_insert(out, Path(folder), design, save)
        for name, expected in {
            "GAIN_LOW": {"Q2.3", "D2.2", "R540.2", "R541.2"},
            "K2_RETURN": {"K2.8", "R540.1"},
            "K3_RETURN": {"K3.8", "R541.1"},
        }.items():
            assert {ref + "." + n for ref, p in pins.items() for n, v in p.items() if v == name} == expected
        for k in ("K2", "K3"):
            assert pins[k]["1"] == "+5V"
        result = dict(
            status="HOLD. C39 insert evaluation only. Confirm TE drive, faults and measured audio.",
            insert=report,
            feedback=feedback,
            plots=artwork,
            shopping=shopping(out, save),
            loaded_dc=c39_dc.study(mesh),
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
    p.add_argument("--mesh", action="store_true")
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    print(verify(a.review, a.save, a.mesh))
