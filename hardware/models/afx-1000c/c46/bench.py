"""C46 offline tests for one serial. Reuse C44 input, contact and gain records."""

import argparse
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from c44 import bench  # noqa: E402
from c45 import screen  # noqa: E402
from c46 import operating, thermal  # noqa: E402


def verify(pads, coils, ranges):
    with pads.open(encoding="utf-8-sig", newline="") as f:
        static = bench.pads(f)
    with (
        coils.open(encoding="utf-8-sig", newline="") as f,
        ranges.open(encoding="utf-8-sig", newline="") as g,
    ):
        powered = bench.check(f, g, root=ROOT)
    if static["serial"] != powered["serial"]:
        raise ValueError("Use the same C46 serial for all measurements")
    powered["flags"] = static["flags"] + powered["flags"]
    return powered


def unit(directory, with_thermal=False, *, root=ROOT):
    files = {
        name: (directory / (name + ".csv")).read_text(encoding="utf-8-sig")
        for name in ("screen", "pads", "pickup", "ranges", "operating")
    }
    static = bench.pads(io.StringIO(files["pads"]))
    result = bench.check(io.StringIO(files["pickup"]), io.StringIO(files["ranges"]), root=root)
    screen.check(io.StringIO(files["screen"]))
    serials = {row["serial"].strip() for row in csv.DictReader(io.StringIO(files["screen"]))}
    limits = {
        (row["condition"], row["relay"]): float(row["pickup_max_mV"]) + float(row["voltage_error_mV"])
        for row in csv.DictReader(io.StringIO(files["pickup"]))
    }
    loads = operating.review(io.StringIO(files["operating"]), limits)
    serials.update([static["serial"], result["serial"], loads["serial"]])
    if len(serials) != 1:
        raise ValueError("Require one serial across all five records")
    if with_thermal:
        temps = {
            row["relay"]: float(row["winding_C"])
            for row in csv.DictReader(io.StringIO(files["pickup"]))
            if row["condition"] == "hot"
        }
        with (directory / "thermal.csv").open(encoding="utf-8-sig", newline="") as f:
            readings, flags = thermal.review(
                f, loads["serial"], loads["windings"], temps, bank=root.name == "c47"
            )
        result["thermal"] = readings
        result["flags"] += flags
    result["current"] = loads["states"]
    result["flags"] = static["flags"] + result["flags"] + loads["flags"]
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument("--test", action="store_true")
    action.add_argument("--thermal", type=Path, metavar="RECORD_DIRECTORY")
    action.add_argument("--unit", type=Path, metavar="RECORD_DIRECTORY")
    action.add_argument("--pads", type=Path)
    action.add_argument("--records", nargs=3, type=Path, metavar=("PADS", "PICKUP", "RANGES"))
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        bench.tests(root=ROOT)
        operating.tests()
        thermal.tests()
        print("Synthetic C46 static, thermal, contact and gain checks passed")
    else:
        try:
            if a.unit or a.thermal:
                result = unit(a.unit or a.thermal, with_thermal=bool(a.thermal))
            elif a.pads:
                with a.pads.open(encoding="utf-8-sig", newline="") as f:
                    result = bench.pads(f)
            else:
                result = verify(*a.records)
        except (OSError, ValueError, csv.Error) as error:
            p.error(str(error))
        print(json.dumps(result, indent=2))
        sys.exit(int(bool(result["flags"])))
