"""Verify the C50 power project and build a standalone engineering review ZIP."""

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import c28_timing
import c50_build
import c50_fault
from c50 import run

ROOT = c50_build.ROOT


def cad(files):
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        for name, data in files.items():
            target = temp / name
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(data)
        for mode, action, ext, extras in [
            ("sch", "erc", "sch", []),
            ("pcb", "drc", "pcb", ["--schematic-parity", "--all-track-errors"]),
        ]:
            subprocess.run(
                [
                    "kicad-cli",
                    mode,
                    action,
                    "--exit-code-violations",
                    "--severity-all",
                    *extras,
                    "-o",
                    temp / (action + ".rpt"),
                    temp / "power" / ("power.kicad_" + ext),
                ],
                check=True,
            )
        sch = (temp / "erc.rpt").read_text()
        pcb = (temp / "drc.rpt").read_text()
        assert "ERC messages: 0" in sch
        for test in ("DRC violations", "unconnected pads", "Footprint errors"):
            assert "Found 0 " + test in pcb
        assert subprocess.check_output(["kicad-cli", "version"], text=True).startswith("9.")
    return "KiCad 9 ERC, DRC, connectivity and schematic parity passed"


def main(save=False, spice=False, archive=None):
    files = c50_build.generate(save)
    result = dict(
        status="C50 power study only. Hold orders, fabrication, flashing and powered use.",
        one_unit_estimate_NZD="798.01",
        cad=cad(files),
        switch=run.verify(spice or save, save),
        timer=c28_timing.supervisor_budget(3.08, series=(9980, 10020), capacitance=(4.1e-6, 4.9e-6)),
        fault=c50_fault.verify(spice, save),
    )
    report = ROOT / "checks.json"
    if save:
        report.write_text(json.dumps(result, indent=2) + "\n")
    assert json.loads(report.read_text()) == result
    if archive:
        for name in (
            "README.md",
            "checks.json",
            "switch.cir",
            "run.py",
            "switch.json",
            "switch.svg",
            "trip.csv",
            "fine.csv",
        ):
            files[name] = (ROOT / name).read_bytes()
        files["START-HERE.txt"] = (
            result["status"]
            + "\nSee README.md. This package contains one power project only. No fabrication plots or firmware.\n"
        ).encode()
        files["SHA256SUMS"] = "".join(
            f"{hashlib.sha256(v).hexdigest()}  {k}\n" for k, v in sorted(files.items())
        ).encode()
        with ZipFile(archive, "x", ZIP_DEFLATED) as z:
            for name, data in sorted(files.items()):
                z.writestr(name, data)
        with ZipFile(archive) as z:
            assert z.testzip() is None
            assert {k: z.read(k) for k in z.namelist()} == files
    print(result["status"], result["cad"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", action="store_true")
    p.add_argument("--spice", action="store_true")
    p.add_argument("--archive", type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    main(**vars(args))
