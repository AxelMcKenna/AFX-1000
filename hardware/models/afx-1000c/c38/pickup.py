"""C38 offline pickup checks. No hardware control. Voltages and errors in mV."""

import argparse
import csv
import io
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CORNERS = ("room", "hot")
RELAYS = ("K1", "K2", "K3")
FIELDS = (
    "serial condition relay winding_C coil_min_mV pickup_max_mV voltage_error_mV "
    "u39_drop_max_mV u39_out_min_mV u27_min_mV u28_min_mV left_transferred right_transferred evidence"
).split()


def fields(passive):
    # C43 and C44 remove U28. Read the local +5 V at the K3 winding feed.
    return ["k3_pin1_min_mV" if passive and name == "u28_min_mV" else name for name in FIELDS]


def template(*, passive=False, relays=RELAYS):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(fields(passive))
    for state in CORNERS:
        for relay in relays:
            w.writerow(["", state, relay] + [""] * (len(FIELDS) - 3))
    return f.getvalue()


def review(stream, *, te=False, passive=False, relays=RELAYS):
    rows = csv.DictReader(stream, strict=True)
    if rows.fieldnames != fields(passive):
        raise ValueError("Use the pickup.csv columns in order")
    seen = {}
    serials = set()
    flags = []
    gaps = {}
    for n, row in enumerate(rows, 2):
        if None in row or any(v is None or not v.strip() for v in row.values()):
            raise ValueError(f"Incomplete record on line {n}")
        serials.add(row["serial"].strip())
        key = (row["condition"], row["relay"])
        if key in seen or key[0] not in CORNERS or key[1] not in relays:
            raise ValueError(f"Unexpected or duplicate relay record on line {n}")
        nums = [float(row[f]) for f in rows.fieldnames[3:11]]
        if not all(math.isfinite(v) and v > 0 for v in nums):
            raise ValueError(f"Require positive finite measurements and errors on line {n}")
        temp, coil, pickup, error, drop, out, u27, local = nums
        if (
            not 0 < temp <= 150
            or max(coil, pickup, drop, out, u27, local, error) > 6000
            or min(coil, pickup, out, u27, local) < 1000
        ):
            raise ValueError(f"Check Celsius and millivolt units on line {n}")
        if key[0] == "room" and abs(temp - 23) > 1:
            raise ValueError("Use a 23 °C reference winding within 1 °C")
        seen[key] = temp
        tag = " ".join(key)
        gap = coil - pickup - 2 * error
        gaps[tag] = round(gap, 3)
        if gap <= 0:
            flags.append(tag + " has no positive pickup margin including uncertainty")
        gain_te = te and key[1] != "K1"
        if gain_te and coil + error > 4000:
            flags.append(tag + " check ballast and 3 V winding measurement")
        if key[0] == "room" and pickup + error > (3750 if key[1] == "K1" else (2550 if gain_te else 4000)):
            flags.append(tag + " exceeds the room pickup screen")
        if drop + error > 50 or out - error < 4770 or min(u27, local) - error < 4750:
            flags.append(tag + " exceeds the diode loss or local voltage budget")
        if max(out, u27, local, coil) + error > 5250:
            flags.append(tag + " minimum reading already reaches beyond the operating ceiling")
        for pole in ("left_transferred", "right_transferred"):
            if row[pole] not in ("yes", "no"):
                raise ValueError(f"Use yes or no for {pole} on line {n}")
            if row[pole] == "no":
                flags.append(tag + " contact not confirmed on " + pole.split("_")[0])
    if len(seen) != len(CORNERS) * len(relays) or len(serials) != 1:
        raise ValueError("Require one serial and a room and hot record for every relay")
    for relay in relays:
        if seen["hot", relay] <= seen["room", relay]:
            raise ValueError(f"{relay} hot reading must exceed its room temperature")
    return dict(
        serial=next(iter(serials)),
        minimum_pickup_margin_mV=gaps,
        flags=flags,
        status="Investigate before use"
        if flags
        else "Within supplied records only. Engineering hold remains.",
    )


def tests():
    assert template() == (ROOT / "pickup.csv").read_text()
    data = list(csv.reader(io.StringIO(template())))[1:]
    for row in data:
        row[0] = "example"
        row[3:] = [
            "23" if row[1] == "room" else "68",
            "4780",
            "3650" if row[1] == "room" else "4630",
            "5",
            "40",
            "4800",
            "4790",
            "4790",
            "yes",
            "yes",
            "synthetic",
        ]

    def run(batch):
        f = io.StringIO()
        w = csv.writer(f)
        w.writerow(FIELDS)
        w.writerows(batch)
        f.seek(0)
        return review(f)

    ok = run(data)
    assert not ok["flags"] and ok["minimum_pickup_margin_mV"]["hot K3"] == 140
    bad = [
        (0, "mixed"),
        (1, "room"),
        (2, "K4"),
        (3, "21"),
        (4, "4.780"),
        (5, "nan"),
        (6, "0"),
        (6, "inf"),
        (11, "maybe"),
        (13, ""),
    ]
    for i, value in bad:
        copy = [r.copy() for r in data]
        copy[-1][i] = value
        try:
            run(copy)
        except ValueError:
            continue
        raise AssertionError((i, value))
    for i, value in [
        (4, "4640"),
        (5, "4770"),
        (7, "46"),
        (8, "4774"),
        (9, "4754"),
        (10, "4754"),
        (11, "no"),
        (12, "no"),
    ]:
        copy = [r.copy() for r in data]
        copy[-1][i] = value
        assert run(copy)["flags"]
    data[1][5] = "3996"
    assert run(data)["flags"] == ["room K2 exceeds the room pickup screen"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--test", action="store_true")
    group.add_argument("--record", type=Path)
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        tests()
        print("Synthetic pickup checks passed")
    else:
        try:
            with a.record.open(encoding="utf-8-sig", newline="") as f:
                result = review(f)
        except (OSError, ValueError, csv.Error) as exc:
            p.error(str(exc))
        print(json.dumps(result, indent=2))
        sys.exit(int(bool(result["flags"])))
