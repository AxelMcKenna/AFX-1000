"""C43 offline check. Require paired winding and stereo range records from one unit."""

import argparse
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "c38"))
import pickup  # noqa: E402
import ranges  # noqa: E402


def check(windings, levels):
    coils = pickup.review(windings, te=True, passive=True)
    gain = ranges.review(levels, root=ROOT)
    if coils["serial"] != gain["serial"]:
        raise ValueError("Use the same C43 serial for both records")
    return dict(
        serial=coils["serial"],
        winding_margin_mV=coils["minimum_pickup_margin_mV"],
        changes_vs_main=gain["changes_vs_main"],
        flags=coils["flags"] + gain["flags"],
        status="HOLD for independent review, thermal, timing, fault and audio evidence",
    )


def tests():
    pickup.tests()
    ranges.tests(ROOT)
    assert pickup.template(passive=True) == (ROOT / "pickup.csv").read_text()
    co = list(csv.reader(io.StringIO(pickup.template(passive=True))))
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
        r[4:] = [100, v, v, 98, 0.2, "synthetic"]

    def stream(rows):
        f = io.StringIO()
        csv.writer(f).writerows(rows)
        f.seek(0)
        return f

    def run():
        return check(stream(co), stream(lv))

    result = run()
    assert not result["flags"] and result["winding_margin_mV"]["hot K3"] == 260
    for row, key, val in [(co[2], 5, 2546), (co[3], 4, 4780), (lv[5], 5, 14), (lv[5], 6, 14)]:
        prev = row[key]
        row[key] = val
        assert run()["flags"]
        row[key] = prev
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
    action.add_argument("--records", nargs=2, type=Path, metavar=("PICKUP", "RANGES"))
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        tests()
        print("C43 winding and gain diagnostics passed synthetic checks")
    else:
        try:
            with (
                a.records[0].open(encoding="utf-8-sig", newline="") as f,
                a.records[1].open(encoding="utf-8-sig", newline="") as g,
            ):
                result = check(f, g)
        except (OSError, ValueError, csv.Error) as exc:
            p.error(str(exc))
        print(json.dumps(result, indent=2))
        sys.exit(int(bool(result["flags"])))
