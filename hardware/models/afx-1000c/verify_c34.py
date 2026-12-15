"""Check the C34 feedback and relay nets, loads, placements and matched board set."""

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c31_dc
import c33_design
import c33_fault
import c34_build as build
import c34_feedback
import c34_rail
import verify_c33
from c34_design import AUDIO, BASE, BEFORE, NEW, ROOT, contract
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import plots, run
from verify_c22 import quote_checks
from verify_c32 import artwork


def export(out, old, mesh=False):
    cost = build.generate()
    c34_feedback.probes()
    run("python3", ROOT / "sequence.py", "--test")
    history = json.loads((BEFORE / "checks.json").read_text())
    assert (old / "checks.json").read_bytes() == (BEFORE / "checks.json").read_bytes()
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        audit = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c34_inspect.py", tmp]))
        parts, pins = check(AUDIO, "insert", contract(), tmp)
        logic = c34_feedback.check(parts, pins)
        orientation = rows(tmp / "insert-orientation.csv")
        previous = rows(old / "insert-orientation.csv")
        assert [x for x in orientation if x["ref"] not in NEW] == previous
        assert len(orientation) == 140
        for ref, x, y, angle in [
            ("U38", "70.1625", "-67.15", "0.0"),
            ("R73", "74.05", "-69.05", "0.0"),
            ("R74", "84.1", "-71.65", "0.0"),
            ("C36", "72.725", "-65.55", "180.0"),
        ]:
            (row,) = [r for r in orientation if r["ref"] == ref]
            assert (row["pad_x"], row["pad_y"], row["rotation"]) == (x, y, angle)
        shutil.copy(tmp / "insert-orientation.csv", out)
        shutil.copy(AUDIO / "bom.csv", out / "insert-parts.csv")
        audit["plots"] = plots(tmp, out, "insert", AUDIO / "insert.kicad_pcb", insert_layers=2)
        assert audit["plots"]["round_plated"] == audit["via_count"] + 57
        audit["unchanged_artwork"] = artwork(old, out)
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / "insert-schematic.pdf",
            AUDIO / "insert.kicad_sch",
        )
        for f in old.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.is_file() and f.name.startswith(("panel-", "power-")):
                shutil.copy(f, out)
        report = dict(
            status=history["status"],
            assembly=history["assembly"] | {"insert": "C34"},
            baseline="c33/checks.json",
            baseline_sha256=hashlib.sha256((BEFORE / "checks.json").read_bytes()).hexdigest(),
            insert=audit,
            logic=logic,
            supply=c31_dc.check(
                history["supply"], mesh, ROOT, power=c33_design.POWER, ov_pair=c33_fault.DIVIDER
            ),
            rail=c34_rail.check(mesh),
            wire_count=history["wire_count"],
            order=cost,
            quote_tests_passed=quote_checks(tmp, ROOT),
        )
        (out / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
        return report


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use a new output directory with assertions enabled")
    with tempfile.TemporaryDirectory() as d:
        old = Path(d)
        verify_c33.verify(old, spice, mesh)
        return export(out, old, mesh)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    a = p.parse_args()
    a.review.mkdir(exist_ok=True)
    print(verify(a.review, a.spice, a.mesh)["status"])
