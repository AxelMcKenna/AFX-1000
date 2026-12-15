"""Export C28 with verified C21 panel and C19 insert. No authorisation to order."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c22_dc
import c23_power
import c25_logic
import c25_power
import c25_startup
import c28_build
import c28_fault
import c28_probes
import c28_timing
import verify_c22
import verify_c27
from c28_design import POWER, ROOT, contract, previous
from c28_ports import NETS
from verify_c10 import rows


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use Python assertions and a new empty directory")
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        cost = c28_build.generate()
        subprocess.run(["python3", ROOT / "capture.py", "--test"], check=True)
        assert c28_probes.guide() == (ROOT / "probes.svg").read_text()
        assert c28_probes.guide(True) == (ROOT / "protection.svg").read_text()
        quote_tests = verify_c22.quote_checks(tmp, ROOT)
        carrier = json.loads(
            subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c28_inspect.py", tmp])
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
        for name in ("startup.csv", "reduced.csv", "logic.csv"):
            assert (ROOT / name).read_bytes() == (previous.ROOT / name).read_bytes()
        timing = c25_power.timing(max(r["last_limit_from_ramp_ms"] for r in startup.values()))
        old = {p["ref"]: p["part"] for p in previous.contract()}
        new = {p["ref"]: p["part"] for p in contract()}
        assert {k for k in old if old[k] != new[k]} == {"R4", "R34"}
        assert new["R8"] == "12k 1%"
        # Include 5 uA at U13 in addition to U3, U7 and board leakage.
        timing["ready_high_V"] = 4.5 - 12180 * 8.3e-6
        assert timing["ready_high_V"] > 3.70
        data = c22_dc.copper(mesh, root=ROOT, nets=NETS, flag="--c28")
        dc = c23_power.evaluate(data, POWER / "power.kicad_pcb", "C28", timing)
        dc["copper_revision"] = dc.pop("copper_inherited_from")
        logic = c25_logic.check(dc["timing"], spice)
        window = c28_timing.window()
        transient = c28_fault.check(spice)
        baseline = tmp / "baseline"
        baseline.mkdir()
        history = verify_c27.verify(baseline, spice, mesh)
        assert json.loads(json.dumps(history)) == json.loads((previous.ROOT / "checks.json").read_text())
        for f in baseline.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.name.startswith(("panel-", "insert-")):
                shutil.copy(f, out)
        old_positions = rows(baseline / "power-orientation.csv")
        new_positions = rows(out / "power-orientation.csv")
        assert len(new_positions) == 95
        assert {p["ref"] for p in new_positions} - {p["ref"] for p in old_positions} == {
            "R35",
            "R36",
            "R37",
            "U14",
        }
        summary = {
            "status": "HOLD for independent approval, actual converter and latch tests, thermal, audio, fit and supplier evidence.",
            "assembly": {**history["assembly"], "power": "C28"},
            "power": carrier,
            "wire_count": history["wire_count"],
            "factory_placements_per_panel": history["factory_placements_per_panel"],
            "dc": dc,
            "modelled_line_startup": startup,
            "insert_window": window,
            "independent_arming": c28_timing.check(),
            "u13_pinout": c28_timing.pinout(),
            "insert_transient": transient,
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
