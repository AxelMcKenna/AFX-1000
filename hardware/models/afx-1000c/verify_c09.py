"""Verify both routed boards, fitted references and logical-to-physical C09 interfaces."""

import csv
import json
import math
import subprocess
import tempfile
from pathlib import Path

import verify_c07 as base
from c08 import audio
from c09_controller import ROOT, build
from c09_costs import evaluate, lots
from c09_mechanical import SEAM, H, W, boards, digits, keys, leds, positions, pots, screws, slides


def read(path):
    with (ROOT / path).open() as f:
        return list(csv.DictReader(f))


def check(tmp):
    base.ROOT = ROOT
    parts, pins = base.check("controller", "matrix", build(), tmp)
    base.ROOT = ROOT.parent / "c08"
    levels = base.level(*base.check("audio", "insert", audio(), tmp))
    assert levels == json.loads((base.ROOT / "levels.json").read_text())
    assert [
        pins["J1"][str(i)] for i in range(1, 12)
    ] == "+5V GND +3V3 GND SELECT_N SCLK GND MOSI Q0 VSYNC GND".split()
    for i in range(5):
        p = pins[f"U{i + 2}"]
        assert (p["1"], p["2"], p["9"], p["10"], p["15"]) == (
            "SELECT_N",
            "SCLK",
            f"Q{i}",
            f"Q{i + 1}" if i < 4 else "GND",
            "GND",
        )
        bits = [p[str(k)] for k in (6, 5, 4, 3, 14, 13, 12, 11)]
        if i == 4:
            assert "".join("1" if b == "+3V3" else "0" for b in bits) == "01011010"
        else:
            for j, net in enumerate(bits):
                assert net == f"K{i * 8 + j:02}" == pins[f"J{i + 5}"][str(j + 2)]
                rp = pins[f"U{7 + 2 * i + j // 4}"]
                assert rp[str(j % 4 + 1)] == net and rp[str(8 - j % 4)] == "+3V3"

    def run(test):
        binary = tmp / test
        base.run(
            "g++",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-std=c++20",
            "-O2",
            ROOT / f"firmware/{test}.cpp",
            "-o",
            binary,
        )
        return subprocess.check_output([binary], text=True)

    run("protocol")
    slots = {
        int(row["id"]): (int(row["sw"]), int(row["cs"])) for row in csv.DictReader(run("test").splitlines())
    }
    assert sorted(slots.values()) == [(y, x) for y in range(6) for x in range(16)]
    rows = read("panel.csv")
    original = read("../c08/panel.csv")
    assert len(rows) == len(positions) == 138
    for row, ref in zip(rows, original, strict=True):
        for k in ["function", "index", "destination"]:
            assert row[k] == ref[k]
        t, n = row["function"], int(row["index"])
        assert [float(row[k]) for k in ["x_mm", "y_mm"]] == positions[t, n]
        if t == "pot":
            assert row["source"] == f"D{15 + n}"
        else:
            j, p = row["source"].split(".")
            if t == "key":
                assert pins[j][p] == f"K{n:02}" and pins[j]["1"] == "GND"
            else:
                sw, cs = slots[n]
                assert pins[j][p] == f"CS{cs}" == pins["U1"][str(cs + 1 if cs < 9 else cs + 13)]
                assert row["return_or_feed"] == f"anode to J3.{sw + 1}"
                assert pins["J3"][str(sw + 1)] == pins["U1"][str(10 + sw)] == f"SW{sw}"
                if 69 <= n <= 92:
                    assert (sw - 3, cs) == divmod(n - 69, 8)
    assert evaluate(lots()) == json.loads((ROOT / ("cost-check.json")).read_text())
    assert [{k: str(v) for k, v in r.items()} for r in lots()] == read("orders.csv")
    cuts = read("cuts.csv")
    bins = []
    for length in sorted([int(r["cut_mm"]) for r in cuts], reverse=True):
        for i, total in enumerate(bins):
            if total + length <= 1000:
                bins[i] += length
                break
        else:
            assert length <= 1000
            bins.append(length)
    assert len(bins) <= 30
    print(len(cuts), "links on", len(bins), "one-metre conductors")
    # Top component and underside socket envelopes. Sensors, lever sweep and cables checked separately.
    boxes = []
    for group, w, h in [
        (keys, 11, 11),
        (pots[:2] + pots[6:], 20, 20),
        (pots[2:6], 30, 30),
        ([[109, 135]], 76, 17),
        ([[292, 78]], 37, 24),
        (digits, 13.2, 19.5),
        (leds.values(), 3.8, 3.8),
        (screws, 8, 8),
        (slides, 0, 0),
    ]:
        for p in group:
            x, y = p[:2]
            ww, hh = (p[2] + 2.6, p[3] + 2.6) if not w else (w, h)
            assert x - ww / 2 >= 0 and x + ww / 2 <= W and y - hh / 2 >= 0 and y + hh / 2 <= H
            assert abs(x - SEAM) > ww / 2
            assert all(
                (c == ww == 3.8 and math.hypot(x - a, y - b) >= 3.8)
                or abs(x - a) >= (ww + c) / 2
                or abs(y - b) >= (hh + d) / 2
                for a, b, c, d in boxes
            ), (x, y)
            boxes.append((x, y, ww, hh))
    travel = 2 * (39 - math.degrees(2 * math.asin(8.5 / 51)))
    counts = round(4096 * travel / 360)
    assert 200 <= counts <= 700
    print("Travel", round(travel, 2), "degrees, nominal AS5600 counts", counts)
    assert boards["matrix"][0] + 100 < boards["insert"][0]
    print("C09 native ERC, DRC, parity, key chain, matrix, geometry and budget passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as td:
        check(Path(td))
