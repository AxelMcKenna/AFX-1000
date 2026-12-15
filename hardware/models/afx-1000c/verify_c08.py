"""Check the actual C08 KiCad files, complete order, startup and firmware."""

import csv
import json
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import verify_c07 as base
from c08 import ROOT, audio, panel
from c08_costs import evaluate, lots


def screens(parts, pins, tmp):
    def v(ref):
        return base.number(parts[ref].findtext("value"))

    for ref, nets in {
        "J_BYP1": "MANUAL_N +3V3",
        "R26": "MANUAL_N GND",
        "R57": "+5V SENSE5",
        "R58": "SENSE5 GND",
        "R500": "+5V VREF_2V5",
        "R501": "VREF_2V5 GND",
        "D24": "A24 VIN24",
        "R51": "A24 VMID",
        "R52": "VMID GND",
        "R53": "VMID V24_SENSE",
        "R54": "V24_SENSE GND",
        "C414": "LINE_ISOLATED_L WET_L",
        "R418": "WET_L GND",
        "C413": "AMP_L DAC_L",
        "R416": "LINE_L FB_L",
    }.items():
        for i, n in enumerate(nets.split(), 1):
            assert pins[ref][str(i)] == n
    assert pins["U26"]["5"] == "SENSE5" and pins["U25"]["3"] == pins["U26"]["3"] == "MANUAL_N"

    # Static tolerance screens only. 25 nA assumed sense current, 1.7 uA leakage allowance.
    def trip(upper, lower):
        return 0.405 * 1.05 * (1 + 1.001 * v(upper) / (0.999 * v(lower))) + 25e-9 * 1.001 * v(upper)

    a24 = 24 * 0.96 - 0.6 - 0.02 * 20
    lower = 1 / (1 / (v("R52") * 0.999) + 1 / ((v("R53") + v("R54")) * 0.999))
    vmid = a24 * lower / (lower + v("R51") * 1.001) - 0.005
    ref = 4.75 * v("R501") * 0.999 / (v("R500") * 1.001 + v("R501") * 0.999) - 1.725e-6 * 4800
    margins = dict(
        available_A24_V=a24,
        U26_V=4.75 - trip("R57", "R58"),
        U33_V=vmid - trip("R53", "R54"),
        U32_V=ref - 2.33 * 1.04,
        boost_input_A=24.96 * 0.02 / (0.70 * 4.75),
    )
    assert min(margins.values()) > 0 and margins["boost_input_A"] < 0.5
    (ROOT / "supply.json").write_text(
        json.dumps({k: round(x, 5) for k, x in margins.items()}, indent=2) + "\n"
    )
    # Verify the equivalent circuit against the left channel's fitted values.
    deck = (ROOT / "startup.cir").read_text()
    for line in deck.splitlines()[1:]:
        if line.startswith(("R4", "R5", "C4", "C5")):
            r, _, _, value = line.split()
            if value == "{cout}":
                value = "47u"
            assert abs(base.number(value) - v(r)) < 1e-12, r
    with (ROOT / "transients.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["mode", "three_caps_scale", "ramp_ms", "A24_V", "close_s", "out_10us_V", "out_100ms_V"])
        for mode in ["master", "send"]:
            for factor in [0.8, 1, 1.2]:
                for ramp, rail in [(20, 23.5), (500, 24.96)]:
                    for close in [6, 7.5]:
                        card = (
                            deck.replace("connect=6", f"connect={close}")
                            .replace("20m 23.5", f"{ramp}m {rail}")
                            .replace("47u", f"{47 * factor:g}u")
                            .replace("100u", f"{100 * factor:g}u")
                        )
                        if mode == "send":
                            card = card.replace("36.5k", "18.25k")
                        path = tmp / "model.cir"
                        path.write_text(card)
                        log = subprocess.check_output(["ngspice", "-b", path], text=True)
                        values = [
                            float(re.search("^" + k + r"\s*=\s*([0-9eE+.-]+)", log, re.M)[1])
                            for k in ["step_v", "after_100ms"]
                        ]
                        w.writerow([mode, factor, ramp, rail, close, *values])
                        if close == 7.5:
                            assert abs(values[0]) < 0.005, values


def firmware(tmp):
    # Run C07 logic with a private calibration file under the C08 profile.
    src = ROOT.parent / "c07/firmware"
    out = tmp / "c07/firmware"
    out.mkdir(parents=True)
    for name in ["test.cpp", "Insert.h", "Strip.h"]:
        shutil.copy(src / name, out)
    dest = tmp / "c08/firmware"
    dest.mkdir(parents=True)
    flags = [
        "g++",
        "-std=c++20",
        "-Wall",
        "-Werror",
        "-O3",
        "-DAFX_C07=1",
        "-DAFX_C08=1",
        "-I",
        ROOT.parents[2] / "firmware",
    ]
    data = [
        dict(mode=m, channel=c, dry_v=v, wet_v=v * g)
        for m, v in [("master", 1.228), ("send", 0.316)]
        for c, g in [("L", 0.97), ("R", 1.03)]
    ]
    for trim in [(ROOT / "firmware/Trim.h").read_text(), base.header(data)]:
        (dest / "Trim.h").write_text(trim)
        base.run(*flags, out / "test.cpp", "-o", tmp / "test")
        base.run(tmp / "test")
    base.run(*flags, ROOT / "firmware/relay.cpp", "-o", tmp / "relay")
    base.run(tmp / "relay")


def fit():
    rects = []
    for board, x, y in [
        ("tile", 10, 10),
        ("tile", 94, 10),
        ("tile", 10, 78),
        ("tile", 94, 78),
        ("audio", 184, 10),
    ]:
        w, h = json.loads((ROOT / board / "layout.json").read_text())["board_mm"]
        assert x + w <= 334 and y + h <= 157
        assert all(x >= r + 4 or x + w + 4 <= l or y >= b + 4 or y + h + 4 <= t for l, t, r, b in rects)
        rects.append((x, y, x + w, y + h))


if __name__ == "__main__":
    base.ROOT = ROOT
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        parts, pins = base.check("audio", "insert", audio(), tmp)
        levels = base.level(parts, pins)
        (ROOT / "levels.json").write_text(json.dumps(levels, indent=2) + "\n")
        base.panel(base.check("tile", "tile", panel(), tmp)[1])
        fit()
        firmware(tmp)
        rows = lots()
        assert evaluate(rows) == json.loads((ROOT / "cost-check.json").read_text())
        with (ROOT / "orders.csv").open() as orders:
            assert list(csv.DictReader(orders)) == [{k: str(v) for k, v in r.items()} for r in rows]
        screens(parts, pins, tmp)
        print("C08 native checks, panel, fit, calibration, relay, costs and startup passed")
