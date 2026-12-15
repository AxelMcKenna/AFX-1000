"""Assemble a C16 review and verify the insert against C15."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c16_loss
import c16_power
import c16_spice as spice
import verify_c15 as prior
from c16_design import AUDIO, PART, ROOT, audio, lots, summary
from c16_design import prior as old
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import flashes, plots, run

from hardware.electronics.common.netlists import number


def sweep(name, simulate, rerun, folder=ROOT):
    data = [
        {k: v if k in ("mode", "profile") else float(v) for k, v in row.items()}
        for row in rows(folder / name)
    ]
    if rerun:
        for live, saved in zip(simulate(), data, strict=True):
            assert live.keys() == saved.keys()
            for key, val in live.items():
                assert val == saved[key] if isinstance(val, str) else abs(val - saved[key]) < 1e-6, (
                    key,
                    val,
                    saved,
                )
    return data


def verify(out, tmp, rerun):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use Python without optimisation and an empty review folder")
    base = tmp / "base"
    baseline = base / "plots"
    baseline.mkdir(parents=True)
    report = prior.verify(baseline, base, False)
    assert json.loads(json.dumps(report)) == json.loads((old.ROOT / "checks.json").read_text())
    for entry in baseline.iterdir():
        if not entry.name.startswith("insert-"):
            shutil.move(entry, out / entry.name)
    audit = json.loads(
        subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c16_inspect.py", tmp], text=True)
    )
    parts, pins = check(AUDIO, "insert", audio(), tmp)
    assert all(parts[r].findtext("value") == "100uF 35V" for r in ("C500", "C51", "C54"))
    assert pins["C502"]["1"] == "VREF_2V5"
    assert pins["U33"]["4"] == pins["C55"]["1"] == "CT_LINE" and pins["C55"]["2"] == "GND"
    assert parts["C55"].findtext("value") == "1.5uF 25V X7R 10%"
    assert [(ref, i) for ref, p in pins.items() for i, net in p.items() if net == "CT_LINE"] in (
        [("U33", "4"), ("C55", "1")],
        [("C55", "1"), ("U33", "4")],
    )
    shutil.copy(tmp / "insert-orientation.csv", out)
    shutil.copy(AUDIO / "bom.csv", out / "insert-parts.csv")
    run("kicad-cli", "sch", "export", "pdf", "-o", out / "insert-schematic.pdf", AUDIO / "insert.kicad_sch")
    audit["plots"] = plots(tmp, out, "insert", AUDIO / "insert.kicad_pcb")
    assert audit["plots"]["round_plated"] == 259 and audit["placements"] == 121
    for layer in ("F_Cu", "F_Paste", "F_Mask"):
        marks = flashes(tmp / "insert" / f"insert-{layer}.gbr")
        for x, y in [
            (12175000, -52000000),
            (13825000, -52000000),
            (62562500, -45550000),
            (62562500, -47450000),
            (64437500, -46500000),
            (61137500, -84450000),
            (58862500, -83500000),
            (68050000, -79000000),
            (69950000, -79000000),
            (61175000, -73750000),
            (62825000, -73750000),
            (58840000, -11000000),
            (63160000, -11000000),
        ]:
            assert marks.count((x, y)) == 1
    report["insert"] = audit
    report["assembly"].update(insert="C16", firmware="c15")
    assert rows(ROOT / "orders.csv") == [{k: str(v) for k, v in row.items()} for row in lots()]
    cost = summary()
    assert json.loads((ROOT / "cost-check.json").read_text()) == cost
    assert {r["group"]: float(r["estimated_nzd"]) for r in rows(ROOT / "quote.csv")} == cost["by_group"]
    report["estimated_nzd"] = cost["total"]
    for ref, nets in {
        "R51": "A24 SHUNT",
        "R52": "SHUNT VMID",
        "R61": "SHUNT SHUNT_FB",
        "R62": "SHUNT_FB GND",
        "R53": "VMID MID_SENSE",
        "R63": "MID_SENSE GND",
        "R59": "A24 V24_SENSE",
        "R54": "V24_SENSE GND",
        "R64": "MID_OK +3V3",
        "R60": "VREF_2V5 REF_SENSE",
        "R501": "REF_SENSE GND",
        "U36": "SHUNT SHUNT_FB GND",
        "U33": "EXT_RAILS_OK GND MID_OK CT_LINE V24_SENSE +3V3",
    }.items():
        assert [pins[ref][str(i)] for i in range(1, len(pins[ref]) + 1)] == nets.split()
    assert all(parts[r].findtext("value") == PART for r in ("U26", "U32", "U33", "U34"))
    assert parts["U36"].findtext("value") == "TL431BIDBZR"
    assert pins["U34"]["1"] == "MID_OK" and pins["U34"]["5"] == "MID_SENSE"
    assert pins["U34"]["4"].startswith("unconnected-") and pins["U32"]["5"] == "REF_SENSE"
    assert pins["U24"]["3"] == pins["U24"]["11"] == "HEARTBEAT"
    assert pins["U24"]["5"] == pins["U24"]["12"] == "HEARTBEAT_SEEN"
    assert pins["U24"]["9"] == "RELAY_PERMISSION"
    # Require explicit review of the SPICE decks after any passive change.
    for ref, value in {
        "R51": 4320,
        "R52": 3300,
        "R53": 150000,
        "R63": 33000,
        "R59": 34000,
        "R54": 3010,
        "R61": 36500,
        "R62": 10000,
        "R64": 10000,
        "C51": 100e-6,
        "C52": 100e-9,
        "C54": 100e-6,
    }.items():
        assert abs(number(parts[ref].findtext("value")) / value - 1) < 1e-9, ref
    for channel in ("41", "43"):
        for suffix, value in {
            "C3": 47e-6,
            "C4": 47e-6,
            "C5": 15e-12,
            "R4": 36500,
            "R5": 4990,
            "R6": 36500,
            "R7": 100,
            "R8": 10000,
        }.items():
            ref = suffix[0] + channel + suffix[1]
            assert abs(number(parts[ref].findtext("value")) / value - 1) < 1e-9, ref
    c16_power.update(report["power_screen"], parts)
    margins = report["power_screen"]["supervisor"]
    assert margins["U33"]["min_trip_V"] >= 20.083 and margins["U36"]["max_shunt_V"] <= 12.116
    assert 0 < len(rows(ROOT / "orientation.csv")) == 121 and rows(ROOT / "orientation.csv") == rows(
        out / "insert-orientation.csv"
    )
    run(
        "g++",
        "-std=c++20",
        "-Wall",
        "-Wextra",
        "-Werror",
        "-DAFX_C07",
        "-DAFX_C08",
        "-DAFX_C09",
        "-DAFX_C15",
        "-I",
        ROOT.parents[2] / "firmware",
        ROOT / "heartbeat.cpp",
        "-o",
        tmp / "relay",
    )
    run(tmp / "relay")
    report["modelled_startup"] = spice.cold_summary(sweep("startup.csv", spice.cold, rerun))
    report["modelled_recovery"] = spice.summarize(sweep("recovery.csv", spice.simulate, rerun))
    assert report["modelled_startup"]["max_power_limited_s"] < report["power_screen"]["filter_min_screen_s"]
    loss = c16_loss.summarize(sweep("loss.csv", c16_loss.simulate, rerun))
    assert loss["divider"]["over_5mV"] == 96
    assert not loss["shunt"]["over_5mV"] and not loss["late_trip"]["over_5mV"]
    report["modelled_loss"] = loss
    report["status"] = (
        "HOLD for shunt, timer and supervisor qualification, power and bypass tests, samples, factory review and delivered price"
    )
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--spice", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        out = args.review or Path(d) / "review"
        out.mkdir(exist_ok=True)
        report = verify(out, Path(d), args.spice)
        output = json.dumps(report, indent=2) + "\n"
        (out / "checks.json").write_text(output)
        print(output, end="")
