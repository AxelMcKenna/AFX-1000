"""Synthetic C37D trace regressions. No readings from assembled hardware."""

import csv
import tempfile
from pathlib import Path

import recharge as rc

ERRORS = (0.5, 0.002, 50)


def example():
    # Illustrative CSV. 300 mA for 2 ms puts 550 µC into 110 µF at 25 mA load.
    for n in range(20001):
        t = n / 100
        i = 0 if t < 2 else 300 if t < 4 else 25
        yield (t, i, max(0, min(5, 2.5 * (t - 2))), 0.0 if t < 2 else 0.20, 1.443)


def check():
    rows = list(example())
    valid = rc.review(rows, *ERRORS)
    assert not valid["flags"] and 352 < valid["excess_uC"] < 354
    assert valid["reverse_lower_uC"] == 0 and valid["peak_reverse_upper_mA"] == 0.5
    # A 1 ms, 50 mA return pulse with uncertain edges and 0.5 mA baseline error.
    pulse = rc.review(((t, -50 if 5 <= t < 6 else i, v, a, b) for t, i, v, a, b in rows), *ERRORS)
    assert pulse["peak_reverse_upper_mA"] == 50.5
    assert 49.0 < pulse["reverse_lower_uC"] < 49.01
    assert 52.0 < pulse["reverse_upper_uC"] < 52.02
    assert len(pulse["flags"]) == 1 and pulse["flags"][0].startswith("Reverse")
    ambiguous = rc.review(((t, -0.5 if 5 <= t < 6 else i, v, a, b) for t, i, v, a, b in rows), *ERRORS)
    assert not ambiguous["flags"] and ambiguous["reverse_lower_uC"] == 0
    assert 2.01 < ambiguous["reverse_upper_uC"] < 2.02
    # No credit for earlier idle time. A large later peak remains visible.
    result = rc.review(
        rows[:5000]
        + [(t, 456, rail, avg, trip) for t, _, rail, avg, trip in rows[5000:5400]]
        + rows[5400:],
        *ERRORS,
    )
    assert len(result["flags"]) == 3 and result["conditional_RC_upper_mA"] > 172
    for column, value, flag in [(1, -50, "Reverse"), (1, 490, "Peak"), (3, 1.43, "Comparator")]:
        row = list(rows[550])
        row[column] = value
        result = rc.review(rows[:550] + [tuple(row)] + rows[551:], *ERRORS)
        assert any(text.startswith(flag) for text in result["flags"])
    result = rc.review(((t, 0, v, a, b) for t, _, v, a, b in rows), *ERRORS)
    assert any(text.startswith("Insufficient") for text in result["flags"])
    bad = [
        ([], ERRORS),
        (rows[:500], ERRORS),
        (rows[:200] + rows[201:], ERRORS),
        (rows[:50] + rows[49:], ERRORS),
        (rows, (0, 0.002, 50)),
        (rows, (0.5, float("nan"), 50)),
        (rows, (0.5, 0.002, -10)),
        (rows[501:], ERRORS),
        ([(0, 0, 0, 0)], ERRORS),
    ]
    for col, value in ((0, float("inf")), (1, float("nan")), (2, 5.25), (2, 0), (3, -1), (4, 0)):
        row = list(rows[-1])
        row[col] = value
        bad.append((rows[:-1] + [tuple(row)], ERRORS))
    for trace, errors in bad:
        try:
            rc.review(trace, *errors)
        except ValueError:
            continue
        raise AssertionError("Accepted an invalid trace")
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder) / "synthetic.csv"
        with p.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(rc.FIELDS)
            writer.writerows(rows)
        assert rc.capture(p, *ERRORS) == valid
        p.write_text("time_ms,r39_A,insert_V,avg_V,trip_V\n")
        try:
            rc.capture(p, *ERRORS)
        except ValueError:
            pass
        else:
            raise AssertionError("Accepted wrong current units")
    print(
        f"Synthetic only. Valid CSV matched, reverse bounds checked, six suspect captures flagged, {len(bad) + 1} invalid inputs rejected."
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check()
