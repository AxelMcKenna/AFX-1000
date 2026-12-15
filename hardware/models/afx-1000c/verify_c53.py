"""Verify C53 Home, optionally re-extract copper, simulate the gate and assemble a review archive."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import c52_match as match
import c53_dc
import verify_c52_kit as kit
from c53_build import OLD, ROOT, generate


def main(save, mesh, spice, archive, meshes, sdk):
    assert bool(archive) == bool(meshes) == bool(sdk)

    def record(name, data):
        if save:
            (ROOT / name).write_bytes(data)
        assert (ROOT / name).read_bytes() == data, name

    gate = OLD / "startup/gate"
    subprocess.run([sys.executable, gate / "evaluate.py", *(["--spice"] if spice else [])], check=True)
    board = generate(save)
    dc = c53_dc.check(save, mesh)
    assert dc["layout_mV"]["rising"] < 2
    with tempfile.TemporaryDirectory() as space:
        tmp = Path(space)
        match.stage(tmp, ROOT)
        boards = match.populate(tmp, ROOT)
        report = dict(
            status=kit.STATUS,
            projects=kit.projects(tmp, "C53"),
            leads=match.wires(tmp, boards),
            power=board,
            dc=dc,
        )
        record("assembly.html", match.locator(boards).encode())
        record("non-smt.csv", (tmp / "non-smt.csv").read_bytes())
        if archive:
            report["physical"] = kit.physical(tmp, boards, meshes)
            report["firmware"] = kit.firmware(tmp, sdk)
            record("kit.json", (json.dumps(report, indent=2) + "\n").encode())
            for name in [
                "assembly.html",
                "README.md",
                "kit.json",
                "estimate.csv",
                "overlap.csv",
                "copper.json",
            ]:
                shutil.copyfile(ROOT / name, tmp / name)
            for name in ["screen.csv", "recharge.py", "screen.py"]:
                shutil.copyfile(OLD / name, tmp / name)
            (tmp / "START-HERE.txt").write_text(
                kit.STATUS + "\nRead README.md and open assembly.html locally.\n"
            )
            kit.pack(tmp, archive)
        else:
            saved = json.loads((ROOT / "kit.json").read_text())
            assert all(saved[k] == value for k, value in report.items())
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ["save", "mesh", "spice"]:
        p.add_argument("--" + name, action="store_true")
    for name in ["archive", "meshes", "sdk"]:
        p.add_argument("--" + name, type=Path)
    if not __debug__:
        p.error("Enable assertions")
    main(**vars(p.parse_args()))
