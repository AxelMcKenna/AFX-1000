"""Check the C33 distributor lots, PCB, protection and matched C32 insert."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

import c28_timing
import c31_dc
import c33_build
import c33_design
import c33_fault
import verify_c32
from c33_build import BASE, BEFORE, ROOT
from verify_c10 import rows
from verify_c22 import inspect_plots, quote_checks


def artwork(old, out, board="power"):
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
    name = f"{board}-plots-REVIEW.zip"
    with ZipFile(old / name) as a, ZipFile(out / name) as b:
        assert sorted(a.namelist()) == sorted(b.namelist())
        for n in sorted(a.namelist()):
            if n.endswith(("_Silkscreen.gbr", ".gbrjob")):
                continue
            assert features(a.read(n)) == features(b.read(n)), n
            names.append(n)
    assert len(names) == (9 if board == "insert" else 8)
    return names


def preflight(tmp):
    from c21_dc import HARNESS, resistance

    fw = ROOT / "firmware"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O2",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-DAFX_C07",
            "-DAFX_C08",
            "-DAFX_C09",
            "-DAFX_C15",
            "-DAFX_C33",
            "-I",
            ROOT.parents[2] / "firmware",
            fw / "permission_test.cpp",
            "-o",
            tmp / "permission",
        ],
        check=True,
    )
    subprocess.run([tmp / "permission"], check=True)
    harness = ROOT / "harness.py"

    def run(*args):
        return subprocess.check_output([sys.executable, *args], text=True)

    run(harness, "--test")
    run(harness, "--template", tmp / "harness.csv")
    assert (tmp / "harness.csv").read_bytes() == (ROOT / "harness.csv").read_bytes()
    assert run(ROOT / "branch.py") == (ROOT / "branch.json").read_text()
    form = (ROOT / "harness.html").read_text()
    assert form.count("<tr>") + form.count("<tr class=") == 58
    for r in rows(ROOT / "harness.csv"):
        a = r["plug"]
        pin = r["contact"]
        if r["test"] == "path":
            limit = r["limit"]
            end = r["other"]
            assert f"<td>{a}.{pin}</td><td>{end}</td><td>{limit}</td>" in form
            k = a.split(".")[1]
            if k in HARNESS["direct"]:
                assert float(limit) == resistance(HARNESS["direct"][k], 20)
        else:
            b = r["other"].split(".")[-1]
            assert f"<td>{a}</td><td>{pin} – {b}</td>" in form


def export(out, old, spice=False):
    assert (old / "checks.json").read_bytes() == (BEFORE / "checks.json").read_bytes()
    history = json.loads((BEFORE / "checks.json").read_text())
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        preflight(tmp)
        carrier = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c33_inspect.py", tmp]))
        inspect_plots(ROOT, c33_design.contract(), carrier, tmp, out)
        previous = rows(old / "power-orientation.csv")
        for r in previous:
            r["value"] = c33_design.VALUES.get(r["ref"], r["value"])
        assert previous == rows(out / "power-orientation.csv")
        carrier["same_artwork"] = artwork(old, out)
        assert (ROOT / "capture.py").read_text() == (BASE / "c29/capture.py").read_text().replace(
            "C29 scope", "C33 scope"
        )
        for name in ("tones.py", "wires.csv"):
            assert (ROOT / name).read_bytes() == (BASE / "c29" / name).read_bytes()
        for f in old.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.is_file() and f.name.startswith(("panel-", "insert-")):
                shutil.copy(f, out)
        pair = c33_fault.DIVIDER
        window = c28_timing.window(pair)
        window["nominal_12pF_ns"] = round(0.012 / (1 / pair[0] + 1 / pair[1]), 4)
        window["max_divider_uA"] = round(5.5e6 / (sum(pair) * 0.998), 4)
        assert window["max_divider_uA"] < 300
        report = dict(
            status=history["status"],
            assembly=history["assembly"] | {"power": "C33", "firmware": "c33"},
            application_reference=json.loads((ROOT / "firmware/build-check.json").read_text())[
                "afx_1000c_c33"
            ],
            baseline="c32/checks.json",
            baseline_sha256=hashlib.sha256((BEFORE / "checks.json").read_bytes()).hexdigest(),
            power=carrier,
            window=window,
            supply=c31_dc.check(history["supply"], False, BEFORE, power=c33_design.POWER, ov_pair=pair),
            fault=c33_fault.check(spice),
            wire_count=history["wire_count"],
            order=c33_build.generate(),
            quote_tests_passed=quote_checks(tmp, ROOT),
        )
        (out / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
        return report


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use a new output directory with assertions enabled")
    with tempfile.TemporaryDirectory() as d:
        old = Path(d)
        verify_c32.verify(old, spice, mesh)
        return export(out, old, spice)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    a = p.parse_args()
    a.review.mkdir(exist_ok=True)
    print(verify(a.review, a.spice, a.mesh)["status"])
