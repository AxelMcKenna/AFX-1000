"""Check a single assembly's measured overload limits. No instrument control."""

import argparse
import csv
import io
import itertools
import math
from pathlib import Path

FIELDS = "serial temp_C protected_V delta_current_mA current_error_mA delta_sense_uV sense_error_uV trip_mA trip_error_mA tau_ms tau_error_ms fuse_mOhm fuse_error_mOhm evidence".split()
CORNERS = list(itertools.product(("0", "25", "50"), ("4.55", "5.00", "5.45")))


def encode(rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(FIELDS)
    w.writerows(rows)
    return out.getvalue()


def template():
    return encode([["", t, v] + [""] * (len(FIELDS) - 3) for t, v in CORNERS])


def check(stream):
    rows = csv.DictReader(stream)
    if rows.fieldnames != FIELDS:
        raise ValueError("Use the original screen.csv header")
    trials = set()
    serials = set()
    for n, row in enumerate(rows, 2):
        if None in row or any(v is None or not v.strip() for v in row.values()):
            raise ValueError(f"Line {n} incomplete")
        serials.add(row["serial"].strip())
        trial = row["temp_C"], row["protected_V"]
        if trial in trials or trial not in CORNERS:
            raise ValueError(f"Line {n} duplicate or unexpected corner")
        trials.add(trial)
        vals = [float(row[f]) for f in FIELDS[3:-1]]
        if not all(math.isfinite(v) and v > 0 for v in vals):
            raise ValueError(f"Line {n} requires positive finite values and uncertainties")
        i, di, u, du, trip, dt, tau, dx, fuse, df = vals
        if i - di < 100 or i + di > 300:
            raise ValueError(f"Line {n} current span outside 100 to 300 mA")
        for key, lo, hi, a, b in (
            ("transfer mOhm", (u - du) / (i + di), (u + du) / (i - di), 39.65 * 0.995, 39.65 * 1.005),
            ("trip mA", trip - dt, trip + dt, 301.5, 314.1),
            ("filter ms", tau - dx, tau + dx, 7.88, 12.18),
            ("fuse mOhm", fuse - df, fuse + df, 0, 150),
        ):
            if not (a <= lo <= hi <= b):
                raise ValueError(f"Line {n} {key} outside {a:g}–{b:g} including uncertainty")
    if trials != set(CORNERS) or len(serials) != 1:
        raise ValueError("Require all nine conditions for the same assembly")
    return "Nine static screens passed. HOLD for waveform, fault, thermal, audio, mechanical and independent review."


def test():
    assert template() == Path(__file__).with_name("screen.csv").read_text()
    good = [
        ["SYNTHETIC", t, v, 200, 0.05, 7930, 3, 308, 0.2, 10, 0.1, 130, 1, "synthetic"] for t, v in CORNERS
    ]
    assert check(io.StringIO(encode(good)))

    def reject(rows):
        try:
            check(io.StringIO(encode(rows)))
        except ValueError:
            return
        raise AssertionError("Accepted an invalid measurement")

    reject(good[1:])
    reject(good + [good[0]])
    for index, x in [
        (0, "other"),
        (3, 99),
        (4, 0),
        (5, 7880),
        (6, 50),
        (7, 301.6),
        (8, 7),
        (9, 12.15),
        (10, 3),
        (11, 150),
        (12, float("nan")),
        (13, ""),
    ]:
        bad = [r.copy() for r in good]
        bad[-1][index] = x
        reject(bad)
    print("Synthetic records only. Nine valid rows passed and 14 invalid sets rejected.")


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
            with args.measurements.open() as f:
                print(check(f))
        except (OSError, ValueError) as e:
            parser.error(str(e))
