"""Generate and check unpowered loose harness measurements for C33."""

import argparse
import csv
import itertools
from decimal import Decimal as D
from decimal import InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OHMS_PER_KM = {22: D(60), 24: D(96), 26: D(154)}
MEASURE = ("reading", "error", "evidence")


def plan():
    with (ROOT / "wires.csv").open() as f:
        wires = list(csv.DictReader(f))
    groups = {}
    result = []
    for w in wires:
        key = w["from"]
        pin = w["pin"]
        groups.setdefault(key, []).append(pin)
        # Warm design allocation in mOhm, one mated interface and two ends.
        upper = OHMS_PER_KM[int(w["awg"])] * D(w["length_mm"]) / 1000 + 20 + 4
        result.append(
            dict(
                test="path",
                plug=key,
                contact=pin,
                other=w["to"] + "." + w["target_pin"],
                bound="max",
                limit=str(upper),
                unit="mOhm",
            )
        )
    if len(wires) != 21 or groups.get("W.J24") != ["1", "3"] or len(groups) != 6:
        raise ValueError("Wrong harness revision")
    for key, pins in groups.items():
        for a, b in itertools.combinations(pins, 2):
            result.append(
                dict(
                    test="isolation",
                    plug=key,
                    contact=a,
                    other=key + "." + b,
                    bound="min",
                    limit="1",
                    unit="MOhm",
                )
            )
    if len(result) != 55:
        raise ValueError("Wrong pair count")
    return result


def template(path):
    items = plan()
    with path.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[*items[0], *MEASURE], lineterminator="\n")
        writer.writeheader()
        writer.writerows(items)


def check(records):
    if len(records) != 55:
        raise ValueError(f"Expected 21 paths and 34 isolation pairs. Found {len(records)} records.")
    errors = []
    for n, (test, row) in enumerate(zip(plan(), records, strict=True), 2):
        if set(row) != set(test) | set(MEASURE) or any(row[k] != v for k, v in test.items()):
            raise ValueError(f"Line {n} differs from the C33 plan")
        try:
            reading, error = D(row["reading"]), D(row["error"])
            if not reading.is_finite() or not error.is_finite() or reading < 0 or error <= 0:
                raise ValueError
            if not (row["evidence"] or "").strip():
                raise ValueError
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise ValueError(f"Line {n} needs numeric reading, positive absolute error and evidence") from exc
        limit = D(test["limit"])
        if reading + error > limit if test["bound"] == "max" else reading - error < limit:
            errors.append(f"Line {n} {test['plug']}.{test['contact']} to {test['other']} {test['test']}")
    if errors:
        raise ValueError("Outside screen\n" + "\n".join(errors))


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        table = csv.DictReader(f)
        if table.fieldnames != [*plan()[0], *MEASURE]:
            raise ValueError("Unexpected header")
        check(list(table))


def selftest():
    samples = [
        r | dict(reading="32" if r["test"] == "path" else "2", error="0.1", evidence="synthetic")
        for r in plan()
    ]
    check(samples)
    for i, row in enumerate(samples):
        faulty = samples.copy()
        faulty[i] = row | dict(reading=row["limit"])
        reject(faulty)
    for field, value in [
        ("reading", "NaN"),
        ("reading", "-1"),
        ("error", "0"),
        ("error", "Infinity"),
        ("evidence", ""),
        ("contact", "3"),
        ("limit", "200"),
        ("unit", "Ohm"),
    ]:
        reject([samples[0] | {field: value}, *samples[1:]])
    reject(samples[:-1])
    reject(samples + [samples[0]])
    print("55 boundary violations and 10 malformed records rejected. Synthetic checks only.")


def reject(records):
    try:
        check(records)
    except ValueError:
        return
    raise AssertionError("Invalid harness record accepted")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    opt = parser.add_mutually_exclusive_group(required=True)
    opt.add_argument("--template", type=Path)
    opt.add_argument("--check", type=Path)
    opt.add_argument("--test", action="store_true")
    args = parser.parse_args()
    try:
        if args.test:
            selftest()
        elif args.template:
            template(args.template)
        else:
            read(args.check)
            print(
                "21 loose paths and 34 within-plug pairs meet the entered limits. Inspect evidence. Hold power."
            )
    except (OSError, ValueError, ArithmeticError, csv.Error) as error:
        parser.error(str(error))
