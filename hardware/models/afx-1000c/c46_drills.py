"""Check the released coordinates in each drill export against the case seats."""

import json
import re
from decimal import Decimal as D
from pathlib import Path
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent


def mounts(data):
    lines = data.splitlines()
    assert "METRIC" in lines and "G90" in lines and lines[-1] == "M30"
    assert any("TF.FileFunction,NonPlated" in line for line in lines)
    tools = {}
    active = None
    xy = []
    for line in lines:
        if line.startswith(";"):
            continue
        if match := re.fullmatch(r"(T\d+)C([\d.]+)", line):
            assert match[1] not in tools
            tools[match[1]] = D(match[2])
        elif re.fullmatch(r"T\d+", line):
            active = tools[line]
        elif match := re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line):
            assert active == D("3.2"), line
            xy.append((D(match[1]), D(match[2])))
        elif active == D("3.2"):
            assert line in ("G05", "M30"), line
        elif "X" in line or "Y" in line:
            # Only the small C21 alignment slots may use a routing command.
            assert active == D("1.1") and line.startswith(("G00X", "G01X"))
    return xy


def check(out):
    positions = (BASE / "c10/mechanical/locations.scad").read_text()
    panel = json.loads(re.search(r"^mounts=(.+);$", positions, re.M)[1])
    # Local Excellon Y is up. The three plot origins differ.
    expected = {
        "A": [(x, -y) for x in (4, 96) for y in (4, 96)],
        "W": [(x, 58 - y) for x in (4, 90) for y in (4, 54)],
        "P": [(x - 4, 153 - y) for x, y in panel],
    }
    counts = {}
    for board, stem in [("A", "insert/insert"), ("W", "power"), ("P", "factory-163/panel")]:
        with ZipFile(out / (stem + "-plots-REVIEW.zip")) as z:
            name = Path(stem).name + "-NPTH.drl"
            assert z.namelist().count(name) == 1
            hits = mounts(z.read(name).decode())
            if board == "W":
                power_holes(z.read("power-PTH.drl").decode())
        assert sorted(hits) == sorted(expected[board]), (board, hits, expected[board])
        counts[board] = len(hits)
    assert counts == {"A": 4, "W": 4, "P": 18}
    return counts


def power_holes(data):
    """Catch a stale W drill file even if the M3 holes and SMT placements match."""
    lines = data.splitlines()
    assert "METRIC" in lines and "G90" in lines and lines[-1] == "M30"
    assert any("TF.FileFunction,Plated," in line for line in lines)
    tools = {}
    active = None
    hits = []
    for line in lines:
        if match := re.fullmatch(r"(T\d+)C([\d.]+)", line):
            assert match[1] not in tools
            tools[match[1]] = D(match[2])
        elif re.fullmatch(r"T\d+", line):
            active = tools[line]
        elif match := re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line):
            x, y = D(match[1]), D(match[2])
            if x >= 78 and 10 <= y <= 42:
                hits.append((x, y, active))
    expected = (
        [(90, y, D("0.75")) for y in (12, 14, 16)]
        + [(D("86.25"), y, D("0.8")) for y in (38, 40)]
        + [(x, 22, 1) for x in (78, 83)]
        + [(80, D(y), 1) for y in ("40", "37.46", "34.92")]
    )
    assert sorted(hits) == sorted(expected), hits
