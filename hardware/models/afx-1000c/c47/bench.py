"""C47B offline checks. Measure individual parts before fitting and the complete bank after reflow."""

import argparse
import csv
import io
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from c44 import bench as contacts  # noqa: E402
from c46 import bench, thermal  # noqa: E402

POINTS = ("R541", "R543", "R544", "R545", "bank")
FIELDS = "serial,part,ohm,error_ohm,evidence"
TEMPLATE = FIELDS + "\n" + "".join(f",{part},,,\n" for part in POINTS)


def bank(stream):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != FIELDS.split(","):
        raise ValueError("Use bank.csv fields in order")
    seen = {}
    flags = []
    serials = set()
    for row in reader:
        if None in row or any(not (v and v.strip()) for v in row.values()):
            raise ValueError("Incomplete resistance record")
        part = row["part"]
        if part not in POINTS or part in seen:
            raise ValueError("Unexpected or duplicate part")
        serials.add(row["serial"].strip())
        r, e = float(row["ohm"]), float(row["error_ohm"])
        if not math.isfinite(r + e) or not 0 < e < r <= 1e6:
            raise ValueError("Require finite ohms and absolute uncertainty")
        seen[part] = (r - e, r + e)
        if part != "bank" and (r - e < 81.18 or r + e > 82.82):
            flags.append(part + " check loose 82 ohm 1% part")
    if seen.keys() != set(POINTS) or len(serials) != 1:
        raise ValueError("Require all four parts and bank for one serial")

    def equivalent(i):
        a, b, c, d = (seen[p][i] for p in POINTS[:-1])
        return (a + b) * (c + d) / (a + b + c + d)

    lo, hi = seen["bank"]
    if lo < 80.36 or hi > 83.64:
        flags.append("Check both strings for open joints, wrong parts or bridges")
    # Normalize the four loose and one bank reading to the same temperature.
    # Allow the interconnect resistance separately from measurement errors.
    if hi < equivalent(0) or lo > equivalent(1) + 0.1:
        flags.append("Bank does not agree with individual parts including copper allowance")
    return dict(
        serial=serials.pop(),
        flags=flags,
        expected_ohm=[round(equivalent(i), 4) for i in (0, 1)],
        status="HOLD for independent inspection and qualification",
    )


def tests():
    assert (ROOT / "bank.csv").read_text() == TEMPLATE
    assert (ROOT / "thermal.csv").read_text() == thermal.template(bank=True)
    contacts.tests(root=ROOT)
    data = FIELDS + "\n" + "".join(f"test,{part},82,0.02,sim\n" for part in POINTS)

    def run(s):
        return bank(io.StringIO(s))

    assert not run(data)["flags"]
    for r in (164, 54.67, 83, 0.3):
        assert run(data.replace("bank,82", f"bank,{r}"))["flags"]
    for ref in POINTS[:-1]:
        assert run(data.replace(ref + ",82", ref + ",83"))["flags"]
    for bad in (
        TEMPLATE,
        data.replace("82", "nan"),
        data.replace("0.02", "0"),
        data.replace("test,bank", "other,bank"),
        data.replace("R541", "R543"),
        data.split("test,bank")[0],
    ):
        try:
            run(bad)
        except ValueError:
            continue
        raise AssertionError("Accepted invalid bank record")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--bank", type=Path)
    g.add_argument("--unit", type=Path)
    g.add_argument("--test", action="store_true")
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        tests()
        print("Synthetic C47B resistor, contact and gain checks passed")
    else:
        try:
            with (a.bank or a.unit / "bank.csv").open(encoding="utf-8-sig", newline="") as f:
                result = bank(f)
            if a.unit:
                record = bench.unit(a.unit, with_thermal=True, root=ROOT)
                if record["serial"] != result["serial"]:
                    raise ValueError("Require the same serial for the bank and other sheets")
                record["bank_ohm"] = result["expected_ohm"]
                record["flags"] += result["flags"]
                result = record
        except (OSError, csv.Error, ValueError) as error:
            p.error(str(error))
        print(json.dumps(result, indent=2))
        sys.exit(int(bool(result["flags"])))
