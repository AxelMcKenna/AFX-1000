"""Review C52 + C49 measurements from one serial. No hardware control."""

import argparse
import csv
import io
import itertools
import math
from pathlib import Path

# Centre and absolute uncertainty alternate. No implicit zero uncertainty.
MEASURES = {
    "delta_current_mA": (80, 90),
    "delta_sense_uV": (3152, 3681),
    "trip_mA": (97.0, 108.5),
    "tau_ms": (32.35, 40.76),
    "r40_kOhm": (359.525, 370.475),
    "c38_nF": (90, 110),
    "r41_ohm": (12574.8, 12625.2),
    "r42_ohm": (6177.62, 6202.38),
    "fuse_mOhm": (0, 290),
    "electronics_mA": (0, 25.5),
    "running_mA": (0, 95),
    "charge_uF": (0, 65),
    "r38_kOhm": (99.8, 100.2),
    "u15_mA": (230, 305),
    "limit_ms": (0, 3),
    "u39_drop_mV": (0, 50),
    "residual_mA": (0, 18.70),
    "c500_min_uF": (37.6, 56.4),
    "voltage_excess_mV": (0, 250),
    "peak_charge_uC": (0, 341.25),
}
FIELDS = [
    "serial",
    "temp_C",
    "protected_V",
    *[f for name in MEASURES for f in (name, name + "_error")],
    "evidence",
]
CORNERS = list(itertools.product(("0", "25", "50"), ("4.55", "5.00", "5.45")))


def encode(records):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(FIELDS)
    w.writerows(records)
    return f.getvalue()


def template():
    return encode([["", t, v] + [""] * (len(FIELDS) - 3) for t, v in CORNERS])


def check(stream):
    rows = csv.DictReader(stream, strict=True)
    if rows.fieldnames != FIELDS:
        raise ValueError("Use the C52 screen.csv header")
    serials = set()
    seen = set()
    for n, row in enumerate(rows, 2):
        if None in row or any(v is None or not v.strip() for v in row.values()):
            raise ValueError(f"Line {n} incomplete")
        serials.add(row["serial"].strip())
        corner = row["temp_C"], row["protected_V"]
        if corner in seen or corner not in CORNERS:
            raise ValueError(f"Line {n} unexpected or duplicate condition")
        seen.add(corner)
        intervals = {}
        for name, (lower, upper) in MEASURES.items():
            value = float(row[name])
            error = float(row[name + "_error"])
            lo, hi = value - error, value + error
            if not all(math.isfinite(x) and x > 0 for x in (value, error, lo)) or lo < lower or hi > upper:
                raise ValueError(f"Line {n} check {name} including uncertainty")
            intervals[name] = (lo, hi)
        if intervals["limit_ms"][1] >= 3:
            raise ValueError(f"Line {n} no U15 timing margin")
        if intervals["electronics_mA"][1] > intervals["running_mA"][0]:
            raise ValueError(f"Line {n} inconsistent current allocation")
        if intervals["residual_mA"][1] > intervals["electronics_mA"][0]:
            raise ValueError(f"Line {n} residual exceeds non-coil load")
        if intervals["c500_min_uF"][1] > intervals["charge_uF"][0]:
            raise ValueError(f"Line {n} C500 exceeds total charge capacitance")
        il, ih = intervals["delta_current_mA"]
        vl, vh = intervals["delta_sense_uV"]
        low, high = vl / ih, vh / il
        if not 39.4 <= low <= high <= 40.90:
            raise ValueError(f"Line {n} check installed shunt transfer")
        tl, th = intervals["trip_mA"]
        if th * high < 3972.49 or tl * low > 4264.01:
            raise ValueError(f"Line {n} transfer and trip are inconsistent")
        rl, rh = intervals["r40_kOhm"]
        cl, ch = intervals["c38_nF"]
        tl, th = intervals["tau_ms"]
        if th < rl * cl / 1000 or tl > rh * ch / 1000:
            raise ValueError(f"Line {n} compare measured time constant with effective R and C")
    if seen != set(CORNERS) or len(serials) != 1:
        raise ValueError("Require all nine records from one assembly")
    return "Records within static screens. HOLD for independent waveform, thermal, audio and assembly review."


def test():
    assert Path(__file__).with_name("screen.csv").read_text() == template()
    rows = [
        [
            "demo",
            t,
            v,
            85,
            0.05,
            3400,
            3,
            103,
            0.3,
            36.5,
            0.1,
            365,
            0.5,
            100,
            0.5,
            12600,
            3,
            6190,
            2,
            230,
            3,
            20,
            0.5,
            85,
            0.5,
            60,
            1,
            100,
            0.05,
            265,
            1,
            2.5,
            0.05,
            40,
            2,
            12,
            0.25,
            47,
            1,
            140,
            5,
            315,
            3,
            "example",
        ]
        for t, v in CORNERS
    ]
    assert check(io.StringIO(encode(rows)))

    def reject(batch):
        try:
            check(io.StringIO(encode(batch)))
        except ValueError:
            return
        raise AssertionError("Invalid measurements accepted")

    reject(rows[:-1])
    reject(rows + [rows[0]])
    for name, bad in [
        ("serial", "other"),
        ("temp_C", "45"),
        ("delta_current_mA", 79),
        ("delta_sense_uV", 3498),
        ("delta_sense_uV", "nan"),
        ("trip_mA", 97.5),
        ("trip_mA", 119),
        ("r42_ohm", 8450),
        ("c500_min_uF", 38),
        ("residual_mA", 18.5),
        ("voltage_excess_mV", 246),
        ("peak_charge_uC", 339),
        ("trip_mA", 180),
        ("tau_ms", 37.8),
        ("r40_kOhm", 309),
        ("c38_nF", 90.25),
        ("running_mA", 94.6),
        ("r41_ohm", 8450),
        ("r42_ohm", 10000),
        ("running_mA_error", 0),
        ("charge_uF", 64.5),
        ("r38_kOhm", 64.9),
        ("u15_mA", 230),
        ("u15_mA", 305),
        ("limit_ms", 2.95),
        ("u39_drop_mV", 49),
        ("evidence", ""),
    ]:
        copy = [r.copy() for r in rows]
        copy[0][FIELDS.index(name)] = bad
        reject(copy)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument("--test", action="store_true")
    action.add_argument("--measurements", type=Path)
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        test()
        print("C52 synthetic record checks passed")
    else:
        try:
            with a.measurements.open(encoding="utf-8-sig", newline="") as f:
                print(check(f))
        except (OSError, csv.Error, ValueError) as e:
            p.error(str(e))
