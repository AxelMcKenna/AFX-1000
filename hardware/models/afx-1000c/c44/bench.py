"""C44 offline check. Require paired winding and stereo range records from one unit."""

import argparse
import csv
import io
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "c38"))
import pickup  # noqa: E402
import ranges  # noqa: E402

RELAYS = ("K1", "K3")


# With the insert disconnected, these are three independent meter readings
# of two paths. Check the sum too, to detect drift or a bad probe contact.
RESISTANCE = (13350.0, 2260.0, 15610.0)
HEADER = "serial,channel,series_ohm,shunt_ohm,total_ohm,max_error_ohm,evidence"
BLANK = HEADER + "\n,L,,,,,\n,R,,,,,\n"


def pads(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != HEADER.split(","):
        raise ValueError("Use the pads.csv header in order")
    serials = set()
    seen = set()
    flags = []
    for row in rows:
        if len(row) != 7 or any(not x.strip() for x in row):
            raise ValueError("Incomplete pad measurement")
        serials.add(row[0].strip())
        channel = row[1]
        if channel not in ("L", "R") or channel in seen:
            raise ValueError("Unexpected or duplicate channel")
        seen.add(channel)
        series, shunt, total, error = map(float, row[2:6])
        if not all(math.isfinite(x) and x > 0 for x in (series, shunt, total, error)):
            raise ValueError("Use finite positive ohms including uncertainty")
        for label, value, target in zip(
            ("series", "shunt", "total"), (series, shunt, total), RESISTANCE, strict=True
        ):
            if abs(value - target) + error > 0.01 * target:
                flags.append(f"{channel} check {label} path or meter error")
        if abs(series + shunt - total) > 3 * error:
            flags.append(f"{channel} inconsistent readings")
    if len(serials) != 1 or len(seen) != 2:
        raise ValueError("Require both channels of one insert")
    return dict(
        serial=serials.pop(), flags=flags, status="HOLD pending inspection and separate electrical review"
    )


def test_pads():
    assert BLANK == (ROOT / "pads.csv").read_text()

    def sample(s=13350, p=2260, t=15610, e=2):
        return io.StringIO(HEADER + f"\nA,L,{s},{p},{t},{e},demo\nA,R,13350,2260,15610,2,demo\n")

    assert not pads(sample())["flags"]
    for record in (sample(10680, 2260, 12940), sample(13350, 2825, 16175), sample(t=15630), sample(e=23)):
        assert pads(record)["flags"]
    for record in (
        sample(p="NaN"),
        sample(e=0),
        io.StringIO(BLANK),
        io.StringIO(sample().getvalue().replace("A,R", "B,R")),
    ):
        try:
            pads(record)
        except ValueError:
            continue
        raise AssertionError("Bad pad record accepted")


def check(windings, levels, *, root=ROOT):
    coils = pickup.review(windings, te=True, passive=True, relays=RELAYS)
    gain = ranges.review(levels, root=root)
    if coils["serial"] != gain["serial"]:
        raise ValueError("Use the same unit serial for both records")
    return dict(
        serial=coils["serial"],
        winding_margin_mV=coils["minimum_pickup_margin_mV"],
        changes_vs_main=gain["changes_vs_main"],
        flags=coils["flags"] + gain["flags"],
        status="HOLD for independent review, thermal, timing, fault and audio evidence",
    )


def tests(root=ROOT):
    test_pads()
    pickup.tests()
    assert ranges.template() == (ROOT.parent / "c38/ranges.csv").read_text()
    assert pickup.template(passive=True, relays=RELAYS) == (ROOT / "pickup.csv").read_text()
    co = list(csv.reader(io.StringIO(pickup.template(passive=True, relays=RELAYS))))
    lv = list(csv.reader(io.StringIO(ranges.template())))
    for r in co[1:]:
        r[0] = "demo"
        cold = r[1] == "room"
        r[3:] = [
            23 if cold else 75,
            4780 if r[2] == "K1" else 3320,
            (3600 if cold else 4480) if r[2] == "K1" else (2520 if cold else 3050),
            5,
            40,
            4800,
            4790,
            4790,
            "yes",
            "yes",
            "synthetic",
        ]
    for r in lv[1:]:
        r[0] = "demo"
        v = 28 if r[3] == "send" else 14
        r[4:] = [100, 13, v, 98, 0.2, "synthetic"]

    def stream(rows):
        f = io.StringIO()
        csv.writer(f).writerows(rows)
        f.seek(0)
        return f

    def run():
        return check(stream(co), stream(lv), root=root)

    result = run()
    assert not result["flags"] and result["winding_margin_mV"]["hot K3"] == 260
    for row, key, val in [
        (co[2], 5, 2546),
        (co[4], 4, 4780),
        (co[4], 10, 4750),
        (lv[5], 5, 14),
        (lv[5], 6, 14),
    ]:
        prev = row[key]
        row[key] = val
        assert run()["flags"]
        row[key] = prev
    lv[5][6:8] = [14, 49]
    assert len(run()["flags"]) == 1 and "digital gain" in run()["flags"][0]
    lv[5][6:8] = [28, 98]
    for r in lv[1:]:
        r[0] = "different"
    try:
        run()
    except ValueError:
        return
    raise AssertionError("Mixed serials accepted")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument("--test", action="store_true")
    action.add_argument("--pads", type=Path)
    action.add_argument("--records", nargs=2, type=Path, metavar=("PICKUP", "RANGES"))
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        tests()
        print("C44 winding and gain diagnostics passed synthetic checks")
    else:
        try:
            if a.pads:
                with a.pads.open(encoding="utf-8-sig", newline="") as f:
                    result = pads(f)
            else:
                with (
                    a.records[0].open(encoding="utf-8-sig", newline="") as f,
                    a.records[1].open(encoding="utf-8-sig", newline="") as g,
                ):
                    result = check(f, g)
        except (OSError, ValueError, csv.Error) as exc:
            p.error(str(exc))
        print(json.dumps(result, indent=2))
        sys.exit(int(bool(result["flags"])))
