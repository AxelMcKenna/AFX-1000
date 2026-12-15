"""Screen recorded U5 evidence for one home unit. No control of real hardware."""

import argparse
import csv
import math
from pathlib import Path

PART = "LTC6994CS6-1#TRMPBF"
TESTS = ("cold_start", "hot_start", "hot_restart")
HEADER = (
    "serial",
    "lot",
    "mpn",
    "condition",
    "min_C",
    "max_C",
    "error_C",
    "min_V",
    "max_V",
    "error_V",
    "last_fault_ms",
    "arm_ms",
    "reset_ms",
    "error_ms",
    "trace",
)


def check(rows):
    if len(rows) != len(TESTS) or {r["condition"] for r in rows} != set(TESTS):
        raise ValueError("Need cold start, hot start and hot restart")
    for r in rows:
        if set(r) != set(HEADER) or any(not isinstance(v, str) or not v.strip() for v in r.values()):
            raise ValueError("Incomplete timer record")
    if any(len({r[k].strip() for r in rows}) != 1 for k in ("serial", "lot")):
        raise ValueError("Mixed units or lots")
    if len({r["trace"].strip() for r in rows}) != len(rows):
        raise ValueError("Use separate trace identifiers")
    for r in rows:
        if r["mpn"] != PART:
            raise ValueError("Check the full reel label and grade")
        values = [float(r[k]) for k in HEADER[4:-1]]
        lo, hi, dt, vmin, vmax, dv, last, arm, reset, err = values
        if not all(map(math.isfinite, values)) or min(dt, dv, err) <= 0:
            raise ValueError("Use finite readings and positive uncertainty bounds")
        if lo > hi or lo - dt < 0 or hi + dt > 70:
            raise ValueError("Outside U5 specified temperature")
        if vmin > vmax or vmin - dv < 4.5 or vmax + dv > 5.5:
            raise ValueError("STAR5 outside operating screen")
        if last < 0 or last + err > 588.25 or arm - err < 644.70 or arm + err > 719.68:
            raise ValueError("Startup outside timing screen")
        if reset < 0 or reset + err > 1:
            raise ValueError("ARMED failed to clear promptly")
    return "Timer record within screen only. Engineering hold remains."


def test():
    rows = [
        dict(
            zip(
                HEADER,
                (
                    "sample",
                    "lot-A",
                    PART,
                    name,
                    "10",
                    "58",
                    "2",
                    "4.8",
                    "5.2",
                    ".05",
                    "400",
                    "682",
                    ".01",
                    ".1",
                    name,
                ),
                strict=True,
            )
        )
        for name in TESTS
    ]
    check(rows)
    bad = {
        "serial": "other",
        "lot": "other",
        "mpn": PART.replace("-1", "-2"),
        "trace": TESTS[1],
        "condition": TESTS[1],
        "min_C": "1",
        "max_C": "69",
        "min_V": "4.51",
        "max_V": "5.49",
        "error_V": "nan",
        "error_C": "0",
        "last_fault_ms": "588.2",
        "arm_ms": "644.71",
        "reset_ms": "680",
        "error_ms": "-1",
    }
    for k, v in bad.items():
        try:
            check([dict(rows[0], **{k: v}), *rows[1:]])
        except ValueError:
            continue
        raise AssertionError(k)
    print(f"Synthetic timer test passed. Rejected {len(bad)} invalid records.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--test", action="store_true")
    action.add_argument("--record", type=Path)
    args = parser.parse_args()
    if args.test:
        test()
    else:
        try:
            with args.record.open() as stream:
                reader = csv.DictReader(stream)
                if reader.fieldnames != list(HEADER):
                    raise ValueError("Incorrect timer header")
                print(check(list(reader)))
        except (OSError, ValueError) as e:
            parser.error(str(e))
