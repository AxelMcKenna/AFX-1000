"""Build only the C19 two-layer insert and 163-placement panel variant for review."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

import c17_design as base
import c19_copper
import verify_c17
from c18_costs import placements
from c19_costs import ROOT, validate
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import flashes, plots, run


def quote_checks(tmp, root=ROOT):
    assert (root / "quote.py").read_bytes() == (base.ROOT / "quote.py").read_bytes()
    template = rows(root / "quote.csv")
    path = tmp / "synthetic.csv"
    for value, code in [(None, 2), ("649.99", 0), ("650.00", 1), ("650.01", 1)]:
        if value:
            for r in template:
                r.update(
                    actual_nzd_incl_gst=value if r["group"] == "Audio" else "0",
                    supplier_and_evidence="synthetic test only",
                    all_lots_verified="yes",
                )
        base.write(path, template)
        assert subprocess.run(["python3", root / "quote.py", path], capture_output=True).returncode == code


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use an empty destination with Python assertions enabled")
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        full = tmp / "c17"
        full.mkdir()
        audio = ROOT / "audio"
        audit = json.loads(subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c19_inspect.py", tmp]))
        assert audit["via_count"] == 321 and audit["placements"] == 134
        assert max(audit["close_parallel_mm"].values()) <= 1.2
        assert all(key.split()[1] not in ("SEND", "HEARTBEAT") for key in audit["close_parallel_mm"])
        assert rows(tmp / "insert-orientation.csv") == rows(base.ROOT / "orientation.csv")
        assert (audio / "bom.csv").read_bytes() == (base.AUDIO / "bom.csv").read_bytes()
        check(audio, "insert", base.audio(), tmp)
        shutil.copy(tmp / "insert-orientation.csv", out)
        shutil.copy(audio / "bom.csv", out / "insert-parts.csv")
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / "insert-schematic.pdf",
            audio / "insert.kicad_sch",
        )
        audit["plots"] = plots(tmp, out, "insert", audio / "insert.kicad_pcb", insert_layers=2)
        assert audit["plots"]["round_plated"] == audit["via_count"] + 57
        with ZipFile(out / "insert-plots-REVIEW.zip") as z:
            assert sorted(n for n in z.namelist() if n.endswith("_Cu.gbr")) == [
                "insert-B_Cu.gbr",
                "insert-F_Cu.gbr",
            ]
            job = json.loads(z.read("insert-job.gbrjob"))
            assert job["GeneralSpecs"]["LayerNumber"] == 2
        subprocess.run(["/usr/bin/python3", ROOT.parent / "c19_assembly.py", "--check"], check=True)
        cost = validate()
        quote_checks(tmp)
        baseline = tmp / "prior"
        baseline.mkdir()
        report = verify_c17.verify(full, baseline, spice)
        assert json.loads(json.dumps(report)) == json.loads((base.ROOT / "checks.json").read_text())
        for side in ("F", "B"):
            for layer in ("Mask", "Paste"):
                name = f"insert-{side}_{layer}.gbr"
                assert sorted(flashes(tmp / "insert" / name)) == sorted(flashes(baseline / "insert" / name))
        for f in full.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.is_file() and not f.name.startswith("insert-"):
                shutil.copy(f, out)
        bom, positions = placements(False)
        assert (
            rows(out / "factory-163/assembly-bom.csv") == bom
            and rows(out / "factory-163/positions.csv") == positions
        )
        assert not any("owner-162" in str(f.relative_to(out)) for f in out.rglob("*"))
        summary = dict(
            status="HOLD for sourcing, delivered quote, supplier review, component checks and bench qualification",
            assembly={**report["assembly"], "insert": "C19"},
            circuit_baseline="c17/checks.json",
            factory_placements_per_panel=len(positions),
            factory_U15=True,
            factory_U16=True,
            insert=audit,
            coil_load_copper_drop_mV=c19_copper.check(mesh),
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
    print(verify(args.review, args.spice, args.mesh))
