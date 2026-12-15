"""Recheck the C29 carrier and panel, then export the matched C31 audio board."""

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

import c31_build as build
import c31_dc
import c31_probes
import verify_c29
from c31_build import AUDIO, BASE, NEW, OLD, PREV, ROOT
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
            if not n.endswith(("Edge_Cuts.gbr", "NPTH.drl")):
                continue
            assert features(a.read(n)) == features(b.read(n)), n
            names.append(n)
    assert len(names) == 2
    return names


def export(out, old, mesh=False):
    import c31_logic

    cost = build.generate()
    assert c31_probes.draw() == (ROOT / "relay.svg").read_text()
    run("python3", ROOT / "sequence.py", "--test")
    run("python3", ROOT / "dropout.py", "--test")
    history = json.loads((PREV / "checks.json").read_text())
    assert (old / "checks.json").read_bytes() == (PREV / "checks.json").read_bytes()
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        audit = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c31_inspect.py", tmp]))
        parts, pins = check(AUDIO, "insert", build.contract(), tmp)
        logic = c31_logic.check(parts, pins)
        orientation = rows(tmp / "insert-orientation.csv")
        previous = rows(old / "insert-orientation.csv")
        (u,) = [r for r in previous if r["ref"] == "U35"]
        assert u["value"] == OLD and u["pad_x"] == "64.525" and u["pad_y"] == "-58.19"
        u.update(value=NEW, origin_x="68.0", origin_y="-64.0", pad_x="66.8625", pad_y="-63.05")
        for row in previous:
            if row["ref"] == "C33":
                row.update(origin_x="71.8", origin_y="-63.05", pad_x="70.85", pad_y="-63.05")
            if row["ref"] in build.VALUES:
                row["value"] = build.VALUES[row["ref"]]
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
            assembly=history["assembly"] | {"insert": "C31"},
            baseline="c29/checks.json",
            baseline_sha256=hashlib.sha256((PREV / "checks.json").read_bytes()).hexdigest(),
            insert=audit,
            logic=logic,
            supply=c31_dc.check(history, mesh),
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
        return export(out, old, mesh)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    a = p.parse_args()
    a.review.mkdir(exist_ok=True)
    print(verify(a.review, a.spice, a.mesh)["status"])
