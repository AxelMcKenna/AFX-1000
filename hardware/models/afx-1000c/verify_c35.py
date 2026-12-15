"""Review the routed C35 supply with the exact C34 insert, C21 panel and C33 firmware."""

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c29_probes
import c31_probes
import c35_build
import c35_dc
import c35_design
import c35_fault
import verify_c34
from c35_design import BASE, ROOT
from verify_c10 import rows
from verify_c22 import inspect_plots, quote_checks


def drawings(save=False):
    for name, s in {
        "monitor.svg": c31_probes.draw(ROOT, "C35", monitor=True),
        "probes.svg": c29_probes.guide(False, ROOT).replace("C29", "C35"),
        "protection.svg": c29_probes.guide(True, ROOT).replace("C29", "C35"),
        **{n: (BASE / "c33" / n).read_text().replace("C33", "C35") for n in ("wiring.html", "harness.html")},
    }.items():
        if save:
            (ROOT / name).write_text(s)
        assert (ROOT / name).read_text() == s


def export(out, old, spice=False, mesh=False):
    previous = BASE / "c34/checks.json"
    assert previous.read_bytes() == (old / "checks.json").read_bytes()
    parent = json.loads(previous.read_text())
    drawings()
    subprocess.run(["python3", ROOT / "screen.py", "--test"], check=True)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        carrier = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c35_inspect.py", tmp]))
        inspect_plots(ROOT, c35_design.contract(), carrier, tmp, out)
        prior = rows(old / "power-orientation.csv")
        retained = {r["ref"] for r in prior}
        assert len(retained) == 98
        assert prior == [r for r in rows(out / "power-orientation.csv") if r["ref"] in retained]
        for f in old.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.is_file() and f.name.startswith(("panel-", "insert-")):
                shutil.copy(f, out)
        result = dict(
            status=parent["status"],
            assembly=parent["assembly"] | {"power": "C35"},
            baseline="c34/checks.json",
            baseline_sha256=hashlib.sha256(previous.read_bytes()).hexdigest(),
            power=carrier,
            wire_count=parent["wire_count"],
            supply=c35_dc.check(mesh),
            fault=c35_fault.check(spice),
            order=c35_build.generate(),
            quote_tests_passed=quote_checks(tmp, ROOT),
        )
        (out / "checks.json").write_text(json.dumps(result, indent=2) + "\n")
        return result


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use a new review directory and enable assertions")
    with tempfile.TemporaryDirectory() as d:
        old = Path(d)
        verify_c34.verify(old, spice, mesh)
        return export(out, old, spice, mesh)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    a = p.parse_args()
    a.review.mkdir(exist_ok=True)
    print(verify(a.review, a.spice, a.mesh)["status"])
