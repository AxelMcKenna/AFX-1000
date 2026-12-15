"""Export C25 with verified C21 panel and C19 insert. No authorisation to order."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c24_cycles
import c25_build
import c25_logic
import c25_power
import c25_probes
import c25_startup
import verify_c22
import verify_c24
from c25_design import POWER, ROOT, contract, previous
from verify_c10 import rows


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use Python assertions and a new empty directory")
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        cost = c25_build.generate()
        subprocess.run(["python3", ROOT / "capture.py", "--test"], check=True)
        assert c25_probes.guide() == (ROOT / "probes.svg").read_text()
        quote_tests = verify_c22.quote_checks(tmp, ROOT)
        carrier = json.loads(
            subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c25_inspect.py", tmp])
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
        startup = c25_startup.run(spice)
        dc = c25_power.check(startup, mesh)
        logic = c25_logic.check(dc["timing"], spice)
        audit = c24_cycles.check(spice)
        baseline = tmp / "baseline"
        baseline.mkdir()
        history = verify_c24.verify(baseline, spice, mesh)
        assert json.loads(json.dumps(history)) == json.loads((previous.ROOT / "checks.json").read_text())
        for f in baseline.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.name.startswith(("panel-", "insert-")):
                shutil.copy(f, out)
        old_positions = rows(baseline / "power-orientation.csv")
        new_positions = rows(out / "power-orientation.csv")
        assert len(new_positions) == 57
        assert {p["ref"] for p in new_positions} - {p["ref"] for p in old_positions} == {"U6", "U7", "R21"}
        summary = {
            "status": "HOLD for independent approval, actual converter and latch tests, thermal, audio, fit and supplier evidence.",
            "assembly": {**history["assembly"], "power": "C25"},
            "power": carrier,
            "wire_count": history["wire_count"],
            "factory_placements_per_panel": history["factory_placements_per_panel"],
            "dc": dc,
            "modelled_line_startup": startup,
            "prior_c24_audit": audit,
            "logic": logic,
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
