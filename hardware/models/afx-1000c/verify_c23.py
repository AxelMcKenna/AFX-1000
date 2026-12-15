"""Produce review files for the C23 resistor revision against a verified C22 baseline."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c23_power
import c23_startup
import verify_c22
from c23_design import POWER, ROOT, contract, materials, prior
from verify_c10 import rows


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use Python assertions and a new empty directory")
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        changed = materials()
        quote_tests = verify_c22.quote_checks(tmp, ROOT)
        carrier = json.loads(
            subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c23_inspect.py", tmp])
        )
        verify_c22.inspect_plots(ROOT, contract(), carrier, tmp, out)
        assert rows(POWER / "bom.csv") == [
            dict(
                Reference=p["ref"],
                Part_or_value=p["part"],
                Footprint=p["footprint"],
                Source=p["source"],
                Note=p["note"],
            )
            for p in contract()
        ]
        dc = c23_power.check(False)
        early = dc["timing"]["early_ms"]
        startup = c23_startup.check(spice, early_ms=early)
        reduced = c23_startup.check(spice, reduced=True, early_ms=early)
        assert (
            startup["limited_longer_than_early_trip"] == 0 and reduced["limited_longer_than_early_trip"] == 8
        )
        assert reduced["max_power_limited_s"] > startup["max_power_limited_s"]
        reduced["margin_to_early_trip_ms"] = round(
            dc["timing"]["early_ms"] - 1000 * reduced["max_power_limited_s"], 6
        )
        assert startup["max_power_limited_s"] * 1000 < dc["timing"]["early_ms"]
        baseline = tmp / "baseline"
        baseline.mkdir()
        history = verify_c22.verify(baseline, spice, mesh)
        assert json.loads(json.dumps(history)) == json.loads((prior.ROOT / "checks.json").read_text())
        for f in baseline.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.name.startswith(("panel-", "insert-")):
                shutil.copy(f, out)
        old_positions = rows(baseline / "power-orientation.csv")
        for p in old_positions:
            if p["ref"] in changed:
                p["value"] = changed[p["ref"]]
        assert old_positions == rows(out / "power-orientation.csv")
        summary = {
            **history,
            "status": "HOLD. Reduced boost stress exceeds the earliest trip screen in 8 of 192 cases. Verify current limiting, fault energy, noise, heat, fit, suppliers and independent acceptance.",
            "assembly": {**history["assembly"], "power": "C23"},
            "resistor_changes": changed,
            "power": carrier,
            "dc": dc,
            "modelled_line_startup": startup,
            "reduced_power_stress": reduced,
            "quote_tests_passed": quote_tests,
        }
        (out / "checks.json").write_text(json.dumps(summary, indent=2) + "\n")
        return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    args = p.parse_args()
    args.review.mkdir(exist_ok=True)
    print(verify(args.review, args.spice, args.mesh)["status"])
