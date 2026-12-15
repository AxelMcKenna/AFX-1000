"""Recheck the C29 carrier and panel, then export the matched C30 audio board."""

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

import c30_build as build
import c30_probes
import verify_c29
from c30_build import AUDIO, BASE, NEW, OLD, PREV, ROOT
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import plots, run
from verify_c22 import quote_checks


def artwork(old, out):
    def features(blob):
        # Ignore only the timestamp lines generated independently by KiCad.
        return [
            line
            for line in blob.splitlines()
            if not line.startswith(
                (
                    b"%TF.CreationDate,",
                    b"G04 Created by KiCad",
                    b"; DRILL file {KiCad",
                    b"; #@! TF.CreationDate,",
                )
            )
        ]

    names = []
    name = "insert-plots-REVIEW.zip"
    with ZipFile(old / name) as a, ZipFile(out / name) as b:
        assert sorted(a.namelist()) == sorted(b.namelist())
        for n in sorted(a.namelist()):
            if n.endswith(("_Silkscreen.gbr", ".gbrjob")):
                continue
            assert features(a.read(n)) == features(b.read(n)), n
            names.append(n)
    assert len(names) == 9
    return names


def export(out, old):
    import c30_logic

    cost = build.generate()
    assert c30_probes.draw() == (ROOT / "relay.svg").read_text()
    run("python3", ROOT / "sequence.py", "--test")
    history = json.loads((PREV / "checks.json").read_text())
    assert (old / "checks.json").read_bytes() == (PREV / "checks.json").read_bytes()
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        audit = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c30_inspect.py", tmp]))
        parts, pins = check(AUDIO, "insert", build.contract(), tmp)
        logic = c30_logic.check(parts, pins)
        orientation = rows(tmp / "insert-orientation.csv")
        previous = rows(old / "insert-orientation.csv")
        (u,) = [r for r in previous if r["ref"] == "U35"]
        assert u["value"] == OLD and u["pad_x"] == "64.525" and u["pad_y"] == "-58.19"
        u["value"] = NEW
        assert previous == orientation and len(orientation) == 134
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
            status="HOLD for sequencing, injection current, relay, power, thermal, audio, fit and supplier evidence and independent review.",
            assembly=history["assembly"] | {"insert": "C30"},
            baseline="c29/checks.json",
            baseline_sha256=hashlib.sha256((PREV / "checks.json").read_bytes()).hexdigest(),
            insert=audit,
            logic=logic,
            wire_count=history["wire_count"],
            estimated_nzd=cost["total"],
            allowances_nzd=cost["allowances"],
            quote_tests_passed=quote_checks(tmp, ROOT),
        )
        (out / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
        return report


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use a new output directory with assertions enabled")
    with tempfile.TemporaryDirectory() as d:
        old = Path(d)
        verify_c29.verify(old, spice, mesh)
        return export(out, old)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    a = p.parse_args()
    a.review.mkdir(exist_ok=True)
    print(verify(a.review, a.spice, a.mesh)["status"])
