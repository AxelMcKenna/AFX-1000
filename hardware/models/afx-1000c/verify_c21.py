"""Check the three-board assembly, full harness and 163-placement controller."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

import c21_build
import c21_dc
import verify_c19
from c12_design import contract
from c21_dc import ROOT
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import flashes, plots, run


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use an empty destination with Python assertions enabled")
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        panel = ROOT / "controller"
        cost = c21_build.generate()
        verify_c19.quote_checks(tmp, ROOT)
        report = json.loads(
            subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c21_inspect.py", tmp])
        )
        check(panel, "panel", contract("panel"), tmp)
        shutil.copy(tmp / "panel-orientation.csv", out)
        report["plots"] = plots(tmp, out, "panel", panel / "panel.kicad_pcb", factory_only=True)
        run("kicad-cli", "sch", "export", "pdf", "-o", out / "panel-schematic.pdf", panel / "panel.kicad_sch")
        shutil.copy(panel / "bom.csv", out / "panel-parts.csv")
        full = tmp / "prior"
        full.mkdir()
        previous = verify_c19.verify(full, spice, mesh)
        assert json.loads(json.dumps(previous)) == json.loads((verify_c19.ROOT / "checks.json").read_text())
        assert rows(tmp / "panel-orientation.csv") == rows(full / "panel-orientation.csv")
        for f in ["assembly-bom.csv", "positions.csv"]:
            assert rows(out / "factory-163" / f) == rows(full / "factory-163" / f)
        with ZipFile(full / "factory-163/panel-plots-REVIEW.zip") as prior:
            for name in ["panel-F_Paste.gbr", "panel-F_Mask.gbr", "panel-B_Mask.gbr"]:
                assert sorted(flashes(Path(prior.extract(name, tmp)))) == sorted(
                    flashes(tmp / "panel" / name)
                )
            for name in ["panel-PTH.drl", "panel-NPTH.drl"]:

                def holes(data):
                    return [r for r in data.splitlines() if not r.startswith(b";")]

                assert holes(prior.read(name)) == holes((tmp / "panel" / name).read_bytes())
        for f in full.glob("*"):
            if f.name.startswith(("power-", "insert-")):
                shutil.copy(f, out)
        shutil.copy(ROOT / "power-parts.csv", out)
        summary = dict(
            status="HOLD for loaded supply test, delivered quotes, part qualification, independent review and first article",
            assembly={**previous["assembly"], "panel": "C21", "tray": "C20", "W.J4": "direct leads"},
            panel=report,
            wire_count=len(rows(ROOT / "wires.csv")),
            factory_placements_per_panel=len(rows(out / "factory-163/positions.csv")),
            dc=c21_dc.check(mesh),
            quote_tests_passed=4,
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
