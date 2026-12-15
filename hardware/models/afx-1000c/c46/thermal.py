"""Check whether hot pickup tests cover resistance-derived winding temperatures."""

import csv
import io
import itertools
import math
from pathlib import Path

SPECS = {"K1": (166.7, 70), "K3": (180, 85)}
FIELDS = [
    "serial",
    "relay",
    "reference_C",
    "reference_error_C",
    "reference_ohm",
    "reference_error_ohm",
    "max_air_C",
    "air_error_C",
    "pickup_temp_error_C",
    "soak_min",
    "max_R541_terminal_C",
    "terminal_error_C",
    "evidence",
]


def fields(bank):
    return [name.replace("R541", "bank") if bank else name for name in FIELDS]


def template(bank=False):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(fields(bank))
    for ref in SPECS:
        w.writerow(["", ref] + [""] * 8 + (["na", "na"] if ref == "K1" else ["", ""]) + [""])
    return f.getvalue()


def estimate(tref, rref, r):
    # R(T)=R23*(1+alpha*(T-23)), same alpha for both temperatures.
    # Positive resistances give monotone extrema in each variable.
    temps = [
        23 + ((hot / cold) * (1 + a * (t - 23)) - 1) / a
        for t, cold, hot, a in itertools.product(tref, rref, r, (0.00385, 0.004))
    ]
    if not all(math.isfinite(t) for t in temps):
        raise ValueError("Nonfinite temperature estimate")
    return min(temps), max(temps)


def review(stream, serial, windings, temps, *, bank=False):
    reader = csv.DictReader(stream, strict=True)
    names = fields(bank)
    if reader.fieldnames != names:
        raise ValueError("Use thermal.csv columns in order")
    flags = []
    results = {}
    for row in reader:
        if None in row or any(not x or not x.strip() for x in row.values()):
            raise ValueError("Incomplete thermal row")
        ref = row["relay"]
        if ref not in SPECS or ref in results or row["serial"].strip() != serial:
            raise ValueError("Require K1 and K3 once each for the same serial")
        nominal, limit = SPECS[ref]

        def positive(name):
            value = float(row[name])
            if not math.isfinite(value) or value <= 0 or value > 1e5:
                raise ValueError(f"Invalid {ref} {name}")
            return value

        def span(value, err):
            v, e = positive(value), positive(err)
            if v <= e:
                raise ValueError(f"Unbounded {ref} {value}")
            return v - e, v + e

        tref = span("reference_C", "reference_error_C")
        rref = span("reference_ohm", "reference_error_ohm")
        if tref[0] < 22 or tref[1] > 24:
            raise ValueError("Require reference within 23 ±1 °C including uncertainty")
        r23 = [r / (1 + a * (t - 23)) for r, t, a in itertools.product(rref, tref, (0.00385, 0.004))]
        if min(r23) < nominal * 0.9 or max(r23) > nominal * 1.1:
            flags.append(ref + " check reference resistance and coil identity")
        air = span("max_air_C", "air_error_C")
        if air[1] > limit:
            flags.append(ref + " exceeds ambient screen")
        if positive("soak_min") < 120:
            flags.append(ref + " incomplete closed-case soak")
        if ref == "K3":
            terminal = span(names[10], "terminal_error_C")
            if terminal[1] > 105:
                flags.append("Check ballast terminal temperature")
        elif [row[f] for f in names[10:12]] != ["na", "na"]:
            raise ValueError("Ballast readings belong only on K3")
        err = positive("pickup_temp_error_C")
        lower = temps[ref] - err
        if temps[ref] + err > 85:
            flags.append(ref + " pickup beyond modelled winding temperature")
        readings = {}
        for (state, relay), r in windings.items():
            if relay != ref:
                continue
            lo, hi = estimate(tref, rref, r)
            if lo < 0 or hi > 85:
                flags.append(f"{state} {ref} outside winding study")
            if hi > lower:
                flags.append(f"{state} {ref} hot pickup test does not cover winding estimate")
            readings[state] = (lo, hi)
        if len(readings) != 4:
            raise ValueError(f"Incomplete energised {ref} resistance data")
        hot = max(v[1] for k, v in readings.items() if k.startswith("hot "))
        if hot < max(v[0] for k, v in readings.items() if k.startswith("room ")):
            flags.append(ref + " check hot and room winding records")
        if hot < air[0]:
            flags.append(ref + " check winding resistance against local air")
        results[ref] = dict(
            winding_C={k: [round(t, 2) for t in v] for k, v in readings.items()},
            pickup_test_coverage_C=round(lower - max(v[1] for v in readings.values()), 2),
        )
    if results.keys() != SPECS.keys():
        raise ValueError("Require thermal records for both relays")
    return results, flags


def tests():
    assert Path(__file__).with_suffix(".csv").read_text() == template()
    header = template().splitlines()[0]
    rows = [
        "A,K1,23,0.2,166.7,0.2,45,1,1,125,na,na,synthetic",
        "A,K3,23,0.2,180,0.2,45,1,1,125,54,1,synthetic",
    ]
    resistances = {}
    for ref, (nominal, _) in SPECS.items():
        for state in ("main", "send") if ref == "K1" else ("send_dry", "send"):
            for condition, factor in (("room", 1.01), ("hot", 1.15)):
                resistances[condition + " " + state, ref] = (nominal * factor - 0.2, nominal * factor + 0.2)

    def check(data, hot=75):
        return review(io.StringIO(data), "A", resistances, {"K1": hot, "K3": hot})

    data = "\n".join([header, *rows])
    report, flags = check(data)
    assert not flags and 10 < report["K3"]["pickup_test_coverage_C"] < 15
    assert any("does not cover" in f for f in check(data, 62)[1])
    for old, new in [("54,1", "105,1"), ("45,1", "70,1"), ("125", "119"), ("180", "150")]:
        assert check(data.replace(old, new))[1]
    for bad in [
        template(),
        data.replace("A,K1", "B,K1"),
        data.replace("180", "nan"),
        data.replace("0.2", "0"),
        data + "\n" + rows[0],
        header + "\n" + rows[1],
    ]:
        try:
            check(bad)
        except ValueError:
            continue
        raise AssertionError("Invalid thermal row accepted")
