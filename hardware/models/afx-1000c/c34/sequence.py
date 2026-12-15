"""Screen settled partial-power measurements only. No inference about transition safety."""

import argparse
import csv
import itertools
import math
import tempfile
from pathlib import Path

FIELDS = "logic_on insert_on line_on logic_V insert_V line_V permission_V feedback_drive_V d28_V gate_V left_dry right_dry uncertainty_mV evidence".split()
STATES = list(itertools.product((0, 1), repeat=3))
# Local qualification windows. Every sample is taken with manual bypass active.
BANDS = ((3.20, 3.60), (4.75, 5.25), (22.10, 24.96))


def template(path):
    with path.open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        for state in STATES:
            w.writerow([*state, *([""] * (len(FIELDS) - 3))])


def check(path):
    with path.open() as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError("Use the supplied sequence.csv header")
        rows = list(reader)
    seen = set()
    failures = []
    for number, row in enumerate(rows, 2):
        if None in row or any(v is None or not v.strip() for v in row.values()):
            raise ValueError(f"Line {number} needs every measurement and an evidence reference")
        if any(row[k] not in ("0", "1") for k in FIELDS[:3]):
            raise ValueError(f"Line {number} requires binary rail commands")
        state = tuple(int(row[k]) for k in FIELDS[:3])
        if state in seen:
            raise ValueError(f"Repeated rail state {state}")
        seen.add(state)
        u = float(row["uncertainty_mV"]) / 1000
        if not math.isfinite(u) or u <= 0:
            raise ValueError(f"Invalid uncertainty at line {number}")
        limits = [band if on else (-0.1, 0.2) for band, on in zip(BANDS, state, strict=True)]
        # Local permission, buffer output, D28 and the gate must stay low in manual bypass.
        limits.extend([(-0.1, 0.4)] * 4)
        for k, (lo, hi) in zip(FIELDS[3:10], limits, strict=True):
            val = float(row[k])
            if not math.isfinite(val) or val - u < lo or val + u > hi:
                failures.append(f"{state} {k} outside {lo:g} to {hi:g} V including uncertainty")
        for contact in ("left_dry", "right_dry"):
            if row[contact] != "1":
                failures.append(f"{state} {contact} not confirmed")
    if seen != set(STATES):
        raise ValueError("All eight settled rail combinations are required")
    if failures:
        raise ValueError("\n".join(failures))
    return "Eight settled electrical screens passed. HOLD for scope traces, current measurements and independent review."


def test():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "synthetic.csv"
        template(p)
        if p.read_bytes() != Path(__file__).with_name("sequence.csv").read_bytes():
            raise AssertionError("Stale template")
        records = [
            [
                *state,
                *[v * on for v, on in zip((3.3, 5, 24), state, strict=True)],
                0,
                0,
                0,
                0,
                1,
                1,
                5,
                "synthetic",
            ]
            for state in STATES
        ]

        def save(r):
            with p.open("w") as f:
                w = csv.writer(f)
                w.writerow(FIELDS)
                w.writerows(r)

        def reject():
            try:
                check(p)
            except ValueError:
                return
            raise AssertionError("Bad fixture data accepted")

        reject()
        save(records)
        check(p)
        for r in (records[:-1], records + [records[0]]):
            save(r)
            reject()
        for column, value in (
            (0, 2),
            (3, 0.198),
            (4, 0.25),
            (5, "nan"),
            (6, 0.4),
            (7, 0.399),
            (8, 0.4),
            (9, 0.4),
            (10, 0),
            (11, 0),
            (12, 0),
            (12, "inf"),
            (13, ""),
        ):
            bad = [r.copy() for r in records]
            bad[0][column] = value
            save(bad)
            reject()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--measurements", type=Path)
    args = parser.parse_args()
    if args.test:
        test()
    else:
        try:
            print(check(args.measurements))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
