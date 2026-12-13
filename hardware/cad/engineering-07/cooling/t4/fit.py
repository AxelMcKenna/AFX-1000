"""Check measured extrema, with uncertainty and drift, on an unpowered witness assembly."""

import csv
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTACTS = set(json.loads((ROOT / "cad/layout.json").read_text())["posts"])
WINDOWS = set(json.loads((ROOT.parent / "windows/audit.json").read_text())["openings"])
FIELDS = [
    "ref",
    "gap_min_mm",
    "gap_max_mm",
    "z_budget_mm",
    "recess_max_mm",
    "edge_error_max_mm",
    "spread_max_mm",
    "imprint",
    "ceramic",
]


def check(rows):
    seen = set()
    results = {}
    for row in rows:
        ref = row.get("ref")
        if ref not in CONTACTS or ref in seen or set(row) != set(FIELDS):
            raise ValueError(f"Unknown, duplicate or malformed contact {ref}")
        seen.add(ref)
        try:
            lo, hi, dz, recess, edge, spread = [Decimal(row[key]) for key in FIELDS[1:7]]
        except (TypeError, InvalidOperation) as error:
            raise ValueError(f"Missing or invalid measured value at {ref}") from error
        if (
            not all(x.is_finite() and x >= 0 for x in [lo, hi, dz, recess, edge, spread])
            or lo > hi
            or dz == 0
        ):
            raise ValueError(f"Invalid bounds or missing uncertainty at {ref}")
        if (ref in WINDOWS) != (recess > 0):
            raise ValueError(f"Check finish recess at {ref}")
        minimum, maximum = lo - dz, hi + dz + recess
        issues = []
        if minimum < Decimal("0.07") or maximum > Decimal("0.23"):
            issues.append("gel thickness")
        if edge > Decimal("0.20") or spread > Decimal("0.10"):
            issues.append("edge or spread")
        if row["imprint"] != "full" or row["ceramic"] != "intact":
            issues.append("imprint or ceramic")
        results[ref] = dict(gap_bounds_mm=[str(minimum), str(maximum)], issues=issues)
    if seen != CONTACTS:
        raise ValueError(f"Missing contacts {sorted(CONTACTS - seen)}")
    return results


if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            sys.exit("Expected the T4 fit-template.csv columns")
        try:
            result = check(reader)
        except ValueError as exc:
            sys.exit(str(exc))
    print(json.dumps(result, indent=2))
    if any(r["issues"] for r in result.values()):
        sys.exit("Rework and repeat fit check")
    print("Contact geometry and witness inspection only. Fabrication and power-up remain on hold.")
