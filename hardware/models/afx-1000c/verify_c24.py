"""Export C24 with verified C21 panel and C19 insert. No authorisation to order."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c24_build
import c24_fault
import c24_power
import c24_probes
import c24_startup
import verify_c22
import verify_c23
from c24_design import POWER, ROOT, contract, previous
from verify_c10 import rows


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use Python assertions and a new empty directory")
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        cost = c24_build.generate()
        assert c24_probes.guide() == (ROOT / "probes.svg").read_text()
        subprocess.run(["python3", ROOT / "capture.py", "--test"], check=True)
        quote_tests = verify_c22.quote_checks(tmp, ROOT)
        carrier = json.loads(
            subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c24_inspect.py", tmp])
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
        dc = c24_power.check(mesh)
        early = dc["timing"]["early_ms"]
        startup = c24_startup.check(spice, early_ms=early)
        reduced = c24_startup.check(spice, reduced=True, early_ms=early)
        assert (
            startup["limited_longer_than_early_trip"] == 0 and reduced["limited_longer_than_early_trip"] == 0
        )
        assert reduced["max_power_limited_s"] > startup["max_power_limited_s"]
        reduced["margin_to_early_trip_ms"] = round(
            dc["timing"]["early_ms"] - 1000 * reduced["max_power_limited_s"], 6
        )
        assert startup["max_power_limited_s"] * 1000 < dc["timing"]["early_ms"]
        faults = c24_fault.check(spice)
        assert dc["timing"]["reduced_margin_ms"] > 49.47
        baseline = tmp / "baseline"
        baseline.mkdir()
        history = verify_c23.verify(baseline, spice, mesh)
        assert json.loads(json.dumps(history)) == json.loads((previous.ROOT / "checks.json").read_text())
        for f in baseline.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.name.startswith(("panel-", "insert-")):
                shutil.copy(f, out)
        old_positions = rows(baseline / "power-orientation.csv")
        new_positions = rows(out / "power-orientation.csv")
        assert len(new_positions) == 54 and all(p in new_positions for p in old_positions)
        summary = {
            "status": "HOLD for independent approval, actual converter and latch tests, thermal, audio, fit and supplier evidence.",
            "assembly": {**history["assembly"], "power": "C24"},
            "power": carrier,
            "wire_count": history["wire_count"],
            "factory_placements_per_panel": history["factory_placements_per_panel"],
            "dc": dc,
            "modelled_line_startup": startup,
            "reduced_power_stress": reduced,
            "sustained_fault": faults,
            "quote_tests_passed": quote_tests,
            "estimated_nzd": cost["total"],
            "allowances_nzd": cost["allowances"],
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
