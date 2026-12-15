"""Verify the C51 power project and build a standalone engineering review ZIP."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import c51_build
import c51_capture
import c51_dc
import c51_energy
import c51_fault
import c51_remote
from c51 import restart, run
from verify_c50 import cad

ROOT = c51_build.ROOT


def main(save=False, spice=False, mesh=False, archive=None):
    files, layout = c51_build.generate(save)
    result = dict(
        status="C51 power study only. Hold orders, fabrication, flashing and powered use.",
        one_unit_estimate_NZD="797.79",
        cad=cad(files),
        geometry=layout,
        scope_check=restart.test(),
        synthetic_capture=c51_capture.fixture(),
        switch=run.verify(spice, save),
        simultaneous_limits=c51_dc.check(save, mesh),
        cold_15ohm=c51_energy.check(spice, save),
        fault=c51_fault.verify(spice, save),
        remote_43=c51_remote.check(),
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
            "restart.py",
            "switch.json",
            "energy.csv",
            "overlap.csv",
            "copper.json",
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
    p.add_argument("--mesh", action="store_true")
    p.add_argument("--spice", action="store_true")
    p.add_argument("--archive", type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    main(**vars(args))
