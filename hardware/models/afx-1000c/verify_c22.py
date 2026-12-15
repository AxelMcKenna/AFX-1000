"""Check and export one matched C22 board set for review."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import c22_build
import c22_dc
import c22_startup
import verify_c21
from c22_design import ROOT, contract
from verify_c07 import check
from verify_c12 import flashes, plots, run


def quote_checks(tmp, root=ROOT):
    template = c22_build.rows(root / "quote.csv")
    source = tmp / "test.csv"

    def attempt(records, code=2, expected=""):
        c22_build.write(source, records)
        result = subprocess.run([sys.executable, root / "quote.py", source], capture_output=True, text=True)
        assert result.returncode == code and expected in result.stdout, result

    attempt(template)
    for row in template:
        row.update(
            actual_nzd_incl_gst=row["estimated_nzd"], supplier_and_evidence="fixture", all_lots_verified="yes"
        )
    service = next(r for r in template if r["group"] == "Board service")
    # Normalise this fixture even if the new estimate is over target.
    delivery = next(r for r in template if r["group"] == "Delivery")
    delta = sum(c22_build.D(r["estimated_nzd"]) for r in template) - c22_build.D("648.06")
    delivery["actual_nzd_incl_gst"] = str(c22_build.D(delivery["estimated_nzd"]) - delta)
    for fee, expected in [
        ("1.93", "NZ$649.99 including GST, NZ$0.01 below"),
        ("1.94", "NZ$650.00 including GST, at"),
        ("1.95", "NZ$650.01 including GST, NZ$0.01 above"),
        ("76.94", "NZ$725.00 including GST, NZ$75.00 above"),
    ]:
        service["actual_nzd_incl_gst"] = fee
        attempt(template, 0, expected)
    attempt(template[:-1])
    attempt(template + [service])
    for change in (
        dict(actual_nzd_incl_gst="-1"),
        dict(actual_nzd_incl_gst="3.001"),
        dict(supplier_and_evidence=""),
        dict(all_lots_verified="no"),
        dict(estimated_nzd="1.00"),
    ):
        attempt([r if r is not service else r | change for r in template])
    attempt([r | dict(actual_nzd_incl_gst="0") for r in template])
    return 13


def inspect_plots(root, expected, carrier, tmp, out):
    power = root / "power"
    check(power, "power", expected, tmp)
    shutil.copy(tmp / "power-orientation.csv", out)
    shutil.copy(power / "bom.csv", out / "power-parts.csv")
    carrier["plots"] = plots(tmp, out, "power", power / "power.kicad_pcb")
    pads = {(x, y) for x in (61.6, 64.4) for y in (18, 18.5, 19, 19.5, 20)}
    paste = {
        (x / 1e6, y / 1e6)
        for x, y in flashes(tmp / "power/power-F_Paste.gbr")
        if abs(x / 1e6 - 63) < 1.7 and abs(y / 1e6 - 19) < 1.8
    }
    ep = {(x, y) for x in (62.75, 63.25) for y in (17.47, 20.53)} | {(63, 18.37), (63, 19.63)}
    assert paste == pads | ep
    carrier["plots"]["DRC0010J_paste_flashes"] = len(paste)
    run("python3", root / "tones.py", "--test")
    run("kicad-cli", "sch", "export", "pdf", "-o", out / "power-schematic.pdf", power / "power.kicad_sch")


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use Python assertions and a new empty directory")
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        cost = c22_build.generate()
        quote_tests = quote_checks(tmp)
        carrier = json.loads(
            subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c22_inspect.py", tmp])
        )
        inspect_plots(ROOT, contract(), carrier, tmp, out)
        dc = c22_dc.check(mesh)
        startup = c22_startup.check(spice)
        assert startup["max_power_limited_s"] * 1e3 < dc["timing"]["early_ms"]
        prior = tmp / "previous"
        prior.mkdir()
        history = verify_c21.verify(prior, spice, mesh)
        assert json.loads(json.dumps(history)) == json.loads((ROOT.parent / "c21/checks.json").read_text())
        for f in prior.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.name.startswith(("panel-", "insert-")):
                shutil.copy(f, out)
        summary = dict(
            status="HOLD for supplier confirmation, converter sequencing, current limit, noise, thermal, mechanical and independent qualification",
            assembly={**history["assembly"], "power": "C22"},
            power=carrier,
            wire_count=history["wire_count"],
            factory_placements_per_panel=history["factory_placements_per_panel"],
            dc=dc,
            modelled_line_startup=startup,
            quote_tests_passed=quote_tests,
            estimated_nzd=cost["total"],
            allowances_nzd=cost["allowances"],
        )
        (out / "checks.json").write_text(json.dumps(summary, indent=2) + "\n")
        return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    args = p.parse_args()
    args.review.mkdir(exist_ok=True)
    print(verify(args.review, args.spice, args.mesh)["status"])
