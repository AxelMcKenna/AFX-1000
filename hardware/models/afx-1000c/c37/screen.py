"""Check a single assembly's measured overload limits. No instrument control."""

import argparse
import csv
import io
import itertools
import math
from pathlib import Path

FIELDS = "serial temp_C protected_V delta_current_mA current_error_mA delta_sense_uV sense_error_uV trip_mA trip_error_mA tau_ms tau_error_ms fuse_mOhm fuse_error_mOhm electronics_mA electronics_error_mA running_mA running_error_mA evidence".split()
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
        i, di, u, du, trip, dt, tau, dx, fuse, df, electronics, de, running, dr = vals
        if i - di < 100 or i + di > 125:
            raise ValueError(f"Line {n} current span outside 100 to 125 mA")
        for key, lo, hi, a, b in (
            ("transfer mOhm", (u - du) / (i + di), (u + du) / (i - di), 39.70, 40.50),
            ("trip mA", trip - dt, trip + dt, 196.8, 210),
            ("filter ms", tau - dx, tau + dx, 14.18, 21.93),
            ("fuse mOhm", fuse - df, fuse + df, 0, 290),
            ("electronics mA", electronics - de, electronics + de, 0, 25),
            ("running mA", running - dr, running + dr, electronics + de, 125),
        ):
            if not (a <= lo <= hi <= b):
                raise ValueError(f"Line {n} {key} outside {a:g}–{b:g} including uncertainty")
        # For a rising ramp, the input drop at trip must be compatible with
        # U16, U17 and the actual divider. Enclose both measurement errors.
        lower_uv = (trip - dt) * (u - du) / (i + di)
        upper_uv = (trip + dt) * (u + du) / (i - di)
        if upper_uv < 7983 or lower_uv > 8325:
            raise ValueError(f"Line {n} trip and transfer imply an inconsistent sense voltage")
    if trials != set(CORNERS) or len(serials) != 1:
        raise ValueError("Require all nine conditions for the same assembly")
    return "Nine static screens passed. HOLD for waveform, fault, thermal, audio, mechanical and independent review."


def test():
    assert template() == Path(__file__).with_name("screen.csv").read_text()
    good = [
        ["SYNTHETIC", t, v, 120, 0.05, 4800, 3, 204, 0.2, 18, 0.1, 230, 1, 12, 0.5, 115, 0.5, "synthetic"]
        for t, v in CORNERS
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
        (5, 4992),  # 41.6 mOhm
        (5, 4859),  # Nominally below 40.5, but the uncertainty crosses the limit.
        (5, 4765),  # Lower edge including uncertainty.
        (6, 450),
        (7, 196.9),
        (7, 197.5),  # Within both individual limits but too low at 40 mOhm.
        (7, 209.5),  # Likewise above the input-referred voltage ceiling.
        (7, 209.9),  # A high trip can miss the 22 ohm remote fault.
        (8, 17),
        (9, 21.90),
        (10, 4),
        (11, 290),
        (12, float("nan")),
        (13, 25),
        (14, 0),
        (15, 125),
        (15, 5),
        (16, 0),
        (17, ""),
    ]:
        bad = [r.copy() for r in good]
        bad[-1][index] = x
        reject(bad)
    print("Synthetic records only. Nine valid rows passed and 24 invalid sets rejected.")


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
