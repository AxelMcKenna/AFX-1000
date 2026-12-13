"""Check panel and insert, firmware slot order, loom, footprint registration and paid lots."""

import csv
import json
import math
import subprocess
import tempfile
from pathlib import Path

import verify_c07 as base
from c08 import audio
from c09_controller import build as matrix
from c09_mechanical import digits, keys, leds, pots, slides
from c10_controller import DEST, ROOT, build, mounts
from c10_costs import evaluate, groups, lots


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def check(tmp):
    base.ROOT = ROOT
    _, p = base.check("controller", "panel", build(), tmp)
    base.ROOT = ROOT.parent / "c08"
    parts, insert = base.check("audio", "insert", audio(), tmp)
    assert base.level(parts, insert) == json.loads((base.ROOT / "levels.json").read_text())
    for ref in matrix():
        if not ref["ref"].startswith("J"):
            for pin in ref["pins"]:
                if pin["net"]:
                    assert p[ref["ref"]][pin["number"]] == pin["net"]
    for test in ["test", "protocol"]:
        binary = tmp / test
        base.run(
            "g++",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-std=c++20",
            "-O2",
            ROOT.parent / f"c09/firmware/{test}.cpp",
            "-o",
            binary,
        )
        output = subprocess.check_output([binary], text=True)
        if test == "test":
            slots = {int(r["id"]): (int(r["sw"]), int(r["cs"])) for r in csv.DictReader(output.splitlines())}
    assert sorted(slots.values()) == [(y, x) for y in range(6) for x in range(16)]

    def net(r, *pins):
        return [p[r][str(i)] for i in pins]

    for i, (sw, cs) in slots.items():
        if i in leds:
            pair = net(f"D{i + 1}", 1, 2)
        else:
            d, s = divmod(i - 69, 8)
            pair = net(f"DS{d + 1}", [7, 6, 4, 2, 1, 9, 10, 5][s], 3)
            assert net(f"DS{d + 1}", 8) == pair[1:]
        assert pair == [f"CS{cs}", f"SW{sw}"]
    for i in range(29):
        assert net(f"S{i + 1}", 1, 2) == [f"K{i:02}", "GND"]
    assert net("S30", 1, 2) == ["K29", "GND"]
    assert net("S31", 1, 2) == ["D25", "GND"]
    assert net("S32", 2, 3, 4, 5) == ["MANUAL_N", "+3V3", "D0", "GND"]
    assert net("S33", 1, 2, 4) == ["GND", "K30", "K31"]
    assert (
        net("A1", 1, 8, 9, 10, 11, 12, 13, 14, 15, 32, 33, 34, 35, 38, 39, 40)
        == "D0 D7 D8 Q0 D10 SCL SDA D13 D14 D25 D26 VSYNC D28 +3V3 VIN5 GND".split()
    )
    for i, t in enumerate(("SELECT_N", "SCLK", "MOSI")):
        assert net(f"R{i + 6}", 1, 2) == [("D7", "D8", "D10")[i], t]
    for i in range(10):
        w = f"W{i + 1}"
        assert net(f"P{i + 1}", 1, 2, 3) == ["GND", w, "+3V3A"]
        assert net(f"R{i + 12}", 1, 2) == [w, f"D{15 + i}"]
        assert net(f"C{i + 16}", 1, 2) == [p["A1"][str(22 + i)], "GND"] == [f"D{15 + i}", "GND"]
    for i in range(8):
        assert net(f"E{i + 1}", 1) == net("U15", 8 + i) == [f"E{i}"]
    assert net("U15", 2, 3, 4) == net("U16", 7, 6, 8) == ["SCL", "SDA", "GND"]
    assert net("J5", 1, 2, 3, 4, 5) == net("A1", 16, 17, 18, 19, 20)
    loom = rows(ROOT / "loom.csv")
    assert [(r["plug"], r["pin"], r["net"]) for r in loom] == [
        (j, k, p[j][k]) for j in ["J2", "J4", "J5", "J6"] for k in sorted(p[j])
    ]
    assert net("J4", 1, 2, 3, 4) == ["VIN5", "GND", "+5V", "GND"]
    for r in loom:
        if r["plug"] == "J4":
            continue
        j, pin = r["termination"].split(".")
        assert j == {"J2": "J_BYP1", "J5": "J_AUD1", "J6": "J_BP2"}[r["plug"]] and pin == r["pin"]
        assert insert[j][pin] == {
            "D13": "HEARTBEAT",
            "D26": "DSP_READY",
            "D28": "RELAY_PERMISSION",
            "D14": "SEND",
        }.get(r["net"], r["net"])
    layout = json.loads((DEST / "layout.json").read_text())
    loc = layout["components"]

    def at(ref, xy):
        f = loc[ref]
        assert math.dist([f["x"], f["y"]], xy) < 0.001, ref
        assert f["face"] == ("B.Cu" if ref[0] in "AJ" else "F.Cu")

    for i, xy in enumerate(keys + slides):
        at(f"S{i + 1}", xy[:2])
    for i, xy in enumerate(mounts):
        at(f"H{i + 1}", xy)
    for i, (x, y) in enumerate(pots):
        at(f"P{i + 1}", [x - 7, y - 2.5])
    for i, xy in enumerate(digits):
        at(f"DS{i + 1}", xy)
    for i, xy in leds.items():
        at(f"D{i + 1}", xy)
    for i in range(8):
        at(f"E{i + 1}", [77.5 + i * 9, 135])
    at("U16", [292, 78])
    assert min(math.dist(x, y) for x in mounts for y in keys) > 3.3 + 5.5
    assert min(math.dist(x, y) for x in keys for y in leds.values()) > 5.5 + 1.975
    assert layout["hand_joints"] == 153
    smt = {r["ref"] for _, items in groups() for r in items}
    positions = rows(DEST / "positions.csv")
    assert {r["Designator"] for r in positions} == smt and len(positions) == len(smt) == 163
    for r in positions:
        f = loc[r["Designator"]]
        assert math.isclose(float(r["Mid X"][:-2]), f["x"] - 4)
        assert math.isclose(float(r["Mid Y"][:-2]), 153 - f["y"])
        assert f["face"] == "F.Cu" and float(r["Rotation"]) == f["deg"] % 360
    assert rows(ROOT / "orders.csv") == [{k: str(v) for k, v in r.items()} for r in lots()]
    result = evaluate(lots())
    assert json.loads(json.dumps(result, default=float)) == json.loads((ROOT / "cost-check.json").read_text())
    assert result["total"] < 650
    print("C10 board checks, matrix, harness, placements and cost passed", result["total"])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        check(Path(td))
