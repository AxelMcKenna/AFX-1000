"""Build a serial-specific C33 review image in isolation. Never flashes hardware."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from match import HERE, analyze, digest, render

MODEL = HERE.parents[1]
REFERENCE = json.loads((MODEL / "c33/firmware/build-check.json").read_text())
APP = "afx_1000c_c33"


def build(root, lib, tmp, report):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    header = render(report)
    if report["application_sha256"] != REFERENCE[APP]["sha256"]:
        raise ValueError("Require factory unity gain baseline")
    model = tmp / "hardware/models/afx-1000c"
    ignore = shutil.ignore_patterns("build", "build-*", "__pycache__")
    for directory in ("include", "src/core", "hardware/firmware"):
        shutil.copytree(root / directory, tmp / directory, ignore=ignore)
    for profile in ("c07", "c09", "c15", "c33"):
        shutil.copytree(MODEL / profile / "firmware", model / profile / "firmware", ignore=ignore)
    engine = tmp / "hardware/firmware/full_engine"

    def compile_and_check(dest):
        subprocess.run(
            ["make", "-j4", "PROFILE=c33", f"BUILD_DIR={dest}", f"LIBDAISY_DIR={lib}"],
            cwd=engine,
            check=True,
            stdout=sys.stderr,
        )
        elf = engine / dest / (APP + ".elf")
        data = json.loads(
            subprocess.check_output([sys.executable, model / "c09/firmware/check_image.py", elf])
        )
        return elf, data

    baseline, original = compile_and_check("build-reference")
    if original != REFERENCE:
        raise ValueError("Rebuild does not match the recorded C33 reference")
    (model / "c09/firmware/Trim.h").write_text(header)
    elf, trial = compile_and_check("build-candidate")
    tail = baseline.with_suffix(".bin").read_bytes()[0x80000:]
    if elf.with_suffix(".bin").read_bytes()[0x80000:] != tail:
        raise ValueError("Candidate changed the packed tables")
    audit = dict(
        status="HOLD for independent review and measured retest. No flashing approval.",
        baseline=report,
        candidate=trial[APP],
        tables_sha256=digest(tail),
        header_sha256=digest(header.encode()),
    )
    return elf, audit


def export(root, lib, report, out):
    if out.exists():
        raise ValueError("Use a new output directory")
    with tempfile.TemporaryDirectory() as d:
        elf, audit = build(root, lib, Path(d), report)
        out.mkdir()
        for file in (elf, elf.with_suffix(".bin")):
            shutil.copyfile(file, out / file.name)
        (out / "Trim.h").write_text(render(report))
        (out / "audit.json").write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n")
    print(audit["status"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--serial", required=True)
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--uncertainty-db", type=float, required=True)
    p.add_argument("--libdaisy", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    report = analyze(a.folder, a.serial, a.uncertainty_db, a.image)
    export(MODEL.parents[2], a.libdaisy.resolve(), report, a.out)
