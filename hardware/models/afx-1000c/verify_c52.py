"""Verify the C52 power project and build a standalone engineering review ZIP."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import c52_build
import c52_energy
import c52_fault
import c52_limits
from c52 import recharge, screen
from verify_c50 import cad

ROOT = c52_build.ROOT


def main(save=False, spice=False, archive=None):
    files, layout = c52_build.generate(save)
    screen.test()
    assert screen.MEASURES["trip_mA"] == c52_fault.TRIP
    result = dict(
        status="C52 power study only. Hold orders, fabrication, flashing and powered use.",
        one_unit_estimate_NZD="797.79",
        cad=cad(files),
        geometry=layout,
        normal=c52_limits.normal(),
        recharge_cases=c52_limits.cycles(),
        simultaneous_limits=c52_limits.copper(save),
        trace_tests=recharge.test(),
        energy=c52_energy.check(spice, save),
        fault=c52_fault.verify(spice, save),
    )
    groups = result["fault"]["groups"]
    assert groups["remote_43"]["latched"] == 64 and groups["remote_43"]["kill_ms"][1] < 150
    assert groups["brief_15"]["latched"] == 48 and groups["stress_15"]["latched_before_event"] == 64
    assert groups["remote_47"]["latched"] == 32 and groups["remote_51"]["latched"] == 0
    assert result["normal"]["peak_bound_mA"] < 97.0
    report = ROOT / "checks.json"
    if save:
        report.write_text(json.dumps(result, indent=2) + "\n")
    assert json.loads(report.read_text()) == result
    if archive:
        for name in (
            "README.md",
            "checks.json",
            "recharge.py",
            "screen.py",
            "screen.csv",
            "energy.csv",
            "overlap.csv",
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
