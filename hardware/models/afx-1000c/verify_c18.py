"""Rebuild C17 exports, then issue only the C18 assembly variant into a clean folder."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import verify_c17
from c18_costs import ROOT, placements, previous, validate
from c18_guide import draw
from c18_stencil import make, package
from verify_c10 import rows


def verify(out, spice=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use a new empty directory and Python without optimisation")
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        full = work / "source"
        full.mkdir()
        baseline = verify_c17.verify(full, work, spice)
        assert json.loads(json.dumps(baseline)) == json.loads((previous.ROOT / "checks.json").read_text())
        cost = validate()
        bom, positions = placements(True)
        assert {r["Designator"] for r in rows(full / "factory-163/positions.csv")} == {
            r["Designator"] for r in positions
        } | {"U15"}
        assert [r for r in rows(full / "factory-163/assembly-bom.csv") if r["Designator"] != "U15"] == bom
        info = make(full)
        assert (ROOT / "assembly.svg").read_text() == draw()
        assert (ROOT / "quote.py").read_bytes() == (previous.ROOT / "quote.py").read_bytes()
        # Exercise the price boundary using a disposable, explicitly synthetic record.
        test = work / "synthetic.csv"
        template = rows(ROOT / "quote.csv")
        for amount, code in [(None, 2), ("649.99", 0), ("650.00", 1), ("650.01", 1)]:
            if amount:
                for r in template:
                    r.update(
                        actual_nzd_incl_gst=amount if r["group"] == "Audio" else "0",
                        all_lots_verified="yes",
                        supplier_and_evidence="synthetic test only",
                    )
            previous.write(test, template)
            p = subprocess.run(["python3", ROOT / "quote.py", test], capture_output=True)
            assert p.returncode == code
        panel = out / "C18-panel-fit-U16-omit-U15"
        package(full, panel)
        for name in ["positions.csv", "assembly-bom.csv"]:
            shutil.copy(ROOT / "panel" / name, panel)
        shutil.copytree(ROOT / "stencil", out / "C18-shared-foil")
        for f in full.iterdir():
            if f.is_file():
                shutil.copy(f, out)
        assert not any("owner-162" in str(p.relative_to(out)) for p in out.rglob("*"))
        report = dict(
            status="HOLD for stencil supplier approval, assembly proof, parts, delivered quote and C17 hardware tests",
            unchanged_electronics=baseline["assembly"],
            baseline_checks="c17/checks.json",
            factory_placements_per_panel=len(positions),
            factory_SMT_joints_two_panels=1090,
            factory_U16=True,
            local_U15=True,
            factory_paste_only_change=True,
            quote_tests_passed=4,
            estimated_nzd=cost["total"],
            allowances_nzd=cost["allowances"],
            stencil=info,
        )
        (out / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
        return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    args = p.parse_args()
    args.review.mkdir(exist_ok=True)
    print(verify(args.review, args.spice))
