"""Create a C17 review from clean KiCad exports and verify the C16 baseline first."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c17_fault
import c17_power
import c17_spice
import verify_c16 as earlier
from c17_design import AUDIO, ROOT, WINDOW, audio, lots, prior, summary
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import flashes, plots, run

from hardware.electronics.common.netlists import number


def verify(out, tmp, rerun):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use Python without optimisation and an empty review folder")
    base = tmp / "base"
    baseline = base / "plots"
    baseline.mkdir(parents=True)
    report = earlier.verify(baseline, base, False)
    assert json.loads(json.dumps(report)) == json.loads((prior.ROOT / "checks.json").read_text())
    for file in baseline.iterdir():
        if not file.name.startswith("insert-"):
            shutil.move(file, out / file.name)
    audit = json.loads(
        subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c17_inspect.py", tmp], text=True)
    )
    parts, pins = check(AUDIO, "insert", audio(), tmp)
    assert parts["U34"].findtext("value") == WINDOW and parts["U37"].findtext("value") == "TPS3808G33DBVR"
    for ref, connections in {
        "U34": "MID_OK GND MID_SENSE OV_SENSE +3V3 MID_OK",
        "U37": "MID_OK GND +3V3 NC +3V3 TIMER_VDD",
        "U33": "EXT_RAILS_OK GND MID_OK CT_LINE V24_SENSE TIMER_VDD",
        "R51": "A24 SHUNT",
        "R72": "A24 SHUNT",
        "R71": "SHUNT MID_SENSE",
        "R53": "VMID MID_SENSE",
        "R63": "MID_SENSE GND",
        "R64": "MID_OK +3V3",
        "R65": "SHUNT OV_SENSE",
        "R66": "OV_SENSE GND",
        "R67": "+3V3 TIMER_VDD",
        "C57": "TIMER_VDD GND",
        "C58": "TIMER_VDD GND",
        "C55": "CT_LINE GND",
        "R68": "VMID BIAS_FIRST",
        "R69": "BIAS_FIRST BIAS_FILTERED",
        "R70": "BIAS_FILTERED LINE_BIAS",
        "C59": "BIAS_FIRST GND",
        "C60": "BIAS_FILTERED GND",
    }.items():
        for index, n in enumerate(connections.split(), 1):
            actual = pins[ref][str(index)]
            assert actual.startswith("unconnected-") if n == "NC" else actual == n, (ref, index, actual, n)
    assert pins["U29"]["3"] == pins["U29"]["5"] == "LINE_BIAS"
    for ref, value in {
        "R51": 8450,
        "R72": 8450,
        "R71": 309000,
        "R53": 309000,
        "R63": 6190,
        "R65": 309000,
        "R66": 10000,
        "R67": 2670,
        "R68": 499000,
        "R69": 1e6,
        "R70": 1500,
        "C57": 10e-6,
        "C58": 1e-7,
        "C59": 1e-7,
        "C60": 1e-7,
    }.items():
        assert abs(number(parts[ref].findtext("value")) / value - 1) < 1e-9, ref
    assert audit["placements"] == 134 and audit["via_count"] == 216
    assert rows(ROOT / "orientation.csv") == rows(tmp / "insert-orientation.csv")
    shutil.copy(tmp / "insert-orientation.csv", out)
    shutil.copy(AUDIO / "bom.csv", out / "insert-parts.csv")
    run("kicad-cli", "sch", "export", "pdf", "-o", out / "insert-schematic.pdf", AUDIO / "insert.kicad_sch")
    audit["plots"] = plots(tmp, out, "insert", AUDIO / "insert.kicad_pcb")
    assert audit["plots"]["round_plated"] == 273
    for layer in ("F_Cu", "F_Paste", "F_Mask"):
        marks = flashes(tmp / "insert" / f"insert-{layer}.gbr")
        for x, y in [
            (61.1375, 84.45),
            (58.8625, 82.55),
            (66.8625, 84.05),
            (69.1375, 84.05),
            (68.05, 77),
            (69.95, 77),
            (68.05, 79),
            (69.95, 79),
            (71.325, 50.75),
            (74.275, 54.5),
            (62.825, 34.75),
            (61.65, 40.425),
            (61.65, 42.075),
            (55.625, 77.5),
            (57.275, 77.5),
        ]:
            assert marks.count((round(x * 1e6), round(-y * 1e6))) == 1, (layer, x, y)
    report["insert"] = audit
    report["assembly"]["insert"] = "C17"
    cost = summary()
    assert json.loads((ROOT / "cost-check.json").read_text()) == cost
    assert rows(ROOT / "orders.csv") == [{k: str(v) for k, v in row.items()} for row in lots()]
    assert {r["group"]: float(r["estimated_nzd"]) for r in rows(ROOT / "quote.csv")} == cost["by_group"]
    report["estimated_nzd"] = cost["total"]
    # Recalculate the common power screen from C15 to apply the G18 load change once.
    power = json.loads((prior.prior.ROOT / "checks.json").read_text())["power_screen"]
    c17_power.update(power, parts)
    report["power_screen"] = power
    limits = power["supervisor"]
    assert limits["U36"]["max_shunt_V"] <= 12.116 and limits["U33"]["min_trip_V"] >= 20.083
    assert limits["U34"]["SHUNT"]["max_OV_trip_V"] <= 12.943
    filt = c17_power.bias_filter(parts)
    report["bias_filter"] = filt
    filt["remaining_full_scale_margin_V"] = round(
        limits["U36"]["MAIN_full_scale_margin_V"] - filt["DC_error_at_10nA_each_V"], 6
    )
    assert filt["remaining_full_scale_margin_V"] > 0.25
    for name, (model, summary_fn) in {**c17_spice.runs, **c17_fault.runs}.items():
        data = earlier.sweep(name + ".csv", model, rerun, ROOT)
        report["modelled_" + name] = summary_fn(data)
    assert report["modelled_startup"]["max_power_limited_s"] < power["filter_min_screen_s"]
    assert report["modelled_logic"]["minimum_hold_ms"] >= limits["U37"]["min_time_to_1V8_ms"]
    assert report["modelled_loss"]["divider"]["over_5mV"] == 96
    assert all(report["modelled_loss"][profile]["over_5mV"] == 0 for profile in ("shunt", "late_trip"))
    fault = report["modelled_fault"]
    assert fault["direct"]["over_5mV"] == 32 and fault["filtered"]["over_5mV"] == 0
    assert fault["filtered"]["min_SHUNT_at_65ms_V"] > 12.943
    assert fault["delayed_short"]["over_5mV"] == 32 and fault["short"]["over_5mV"] == 0
    report["status"] = (
        "HOLD for cost above NZD 650, procurement, physical qualification and supplier review"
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
