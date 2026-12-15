"""Assemble a C15 review and verify that only the intended insert and firmware change."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c15_spice as spice
import verify_c14 as prior
from c15_design import AUDIO, ROOT, audio, lots, old, summary
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import flashes, plots, run


def sweep(name, simulate, rerun):
    data = [
        {k: v if k in ("mode", "profile") else float(v) for k, v in row.items()} for row in rows(ROOT / name)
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
        subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c15_inspect.py", tmp], text=True)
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
    assert audit["plots"]["round_plated"] == 254 and audit["placements"] == 113
    for layer in ("F_Cu", "F_Paste", "F_Mask"):
        marks = flashes(tmp / "insert" / f"insert-{layer}.gbr")
        for x, y in [
            (68050000, -79000000),
            (69950000, -79000000),
            (61175000, -73750000),
            (62825000, -73750000),
            (58840000, -11000000),
            (63160000, -11000000),
        ]:
            assert marks.count((x, y)) == 1
    report["insert"] = {**report["insert"], **audit}
    report["assembly"].update(insert="C15", firmware="c15")
    assert rows(ROOT / "orders.csv") == [{k: str(v) for k, v in row.items()} for row in lots()]
    cost = summary()
    assert json.loads((ROOT / "cost-check.json").read_text()) == cost
    assert {r["group"]: float(r["estimated_nzd"]) for r in rows(ROOT / "quote.csv")} == cost["by_group"]
    report["estimated_nzd"] = cost["total"]
    # Additional rail voltage needed to offset a constant VMID sink at trip.
    # With SENSE fixed, solve both divider nodes over the same +/-0.2% error.
    a = 1 / (4700 * 1.002)
    m = 1 / (604000 * 0.998)
    d = 1 / (845000 * 1.002)
    extra = 35e-6 * m / (d * (2 * a + m) + a * m)
    supervisor = report["power_screen"]["supervisor"]
    supervisor["max_rising_with_35uA_V"] = round(supervisor["max_rising_V"] + extra, 6)
    assert supervisor["max_rising_with_35uA_V"] < 22.10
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
        ROOT / "firmware/recovery.cpp",
        "-o",
        tmp / "relay",
    )
    run(tmp / "relay")
    report["modelled_startup"] = spice.cold_summary(sweep("startup.csv", spice.cold, rerun))
    report["modelled_recovery"] = spice.summarize(sweep("recovery.csv", spice.simulate, rerun))
    assert report["modelled_startup"]["max_power_limited_s"] < report["power_screen"]["filter_min_screen_s"]
    report["status"] = (
        "HOLD for timer qualification, power and bypass tests, samples, factory review and delivered price"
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
