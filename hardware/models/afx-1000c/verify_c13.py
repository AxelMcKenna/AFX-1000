"""Repeat C12 regressions, verify the new insert and emit one coherent C13 review."""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import verify_c12 as prior
from c13_design import AUDIO, PREVIOUS, ROOT, audio, lots, summary
from c13_spice import simulate, summarize
from verify_c07 import check as kicad
from verify_c07 import number
from verify_c10 import rows


def envelope():
    parts = {r["Reference"]: r["Part_or_value"] for r in rows(PREVIOUS / "power/bom.csv")}
    r6, r7, r12 = [number(parts[ref]) for ref in ("R6", "R7", "R12")]
    assert (r6, r7, r12) == (10, 10, 10000)
    assert parts["C8"] == "220u 50V" and parts["A1"] == "Pololu U3V9F24"

    # Test limits for the *assembled path*, not assumed manufacturer guarantees.
    def low(vf, current=0.020, hot=False):
        scale = 1.01 * (1 + 0.005 * hot)
        bleed = 24.96 / (r12 * 0.99 * (1 - 0.005 * hot))
        return 23.04 - vf - scale * (r6 * (current + bleed) + r7 * current) - hot * (0.50 * current + 0.050)

    baseline = low(0.60)
    assert abs(baseline - 22.010536) < 1e-6
    qualified = low(0.44, hot=True)
    assert qualified >= 22.1 and low(0.44, 0.025, True) > 22
    assert low(0.6, hot=True) < 22 and low(0.44, 0.026, True) < 22
    return {
        key: round(val, 6)
        for key, val in dict(
            c12_legacy_V=baseline,
            comparison_at_390mV_V=low(0.39),
            screen_at_440mV_V=low(0.44),
            minimum_after_reserves_V=qualified,
            reserve_over_22V_mV=(qualified - 22) * 1000,
            sensitivity_25mA_V=low(0.44, 0.025, True),
            sensitivity_26mA_V=low(0.44, 0.026, True),
            sensitivity_600mV_V=low(0.60, hot=True),
            max_drop_for_22V_V=qualified + 0.44 - 22,
            max_drop_for_22V1_V=qualified + 0.44 - 22.1,
        ).items()
    }


def verify(out, tmp, rerun):
    assert __debug__ and not any(out.iterdir())
    c12 = tmp / "c12"
    c12.mkdir()
    baseline = c12 / "plots"
    baseline.mkdir()
    report = json.loads(prior.check(baseline, c12))
    assert report == json.loads((PREVIOUS / "checks.json").read_text())
    for entry in baseline.iterdir():
        if entry.name.startswith(("power-", "panel-", "owner-", "factory-")):
            shutil.move(entry, out / entry.name)
    audit = json.loads(
        subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c13_inspect.py", tmp], text=True)
    )
    parts, pins = kicad(AUDIO, "insert", audio(), tmp)
    assert parts["D24"].findtext("value") == "STPS2L40AF"
    assert pins["D24"]["1"] == pins["C54"]["1"] == "A24" and pins["D24"]["2"] == pins["J24"]["1"] == "VIN24"
    assert parts["C54"].findtext("value") == "47uF 35V"
    original = {p["ref"]: p for p in prior.contract("insert")}
    for p in audio():
        ref = p["ref"]
        assert p["pins"] == original[ref]["pins"]
        if ref != "D24":
            assert p["part"] == original[ref]["part"]
    shutil.copy(tmp / "insert-orientation.csv", out)
    shutil.copy(AUDIO / "bom.csv", out / "insert-parts.csv")
    prior.run(
        "kicad-cli", "sch", "export", "pdf", "-o", out / "insert-schematic.pdf", AUDIO / "insert.kicad_sch"
    )
    audit["plots"] = prior.plots(tmp, out, "insert", AUDIO / "insert.kicad_pcb")
    for layer in ["F_Cu", "F_Paste", "F_Mask"]:
        file = tmp / "insert" / ("insert-" + layer + ".gbr")
        hits = [(x, y) for x, y in prior.flashes(file) if 57e6 < x < 65e6 and -12e6 < y < -10e6]
        assert hits == [(58840000, -11000000), (63160000, -11000000)], (layer, hits)
        # Verify the actual plot aperture selected at each pad, not only the centres.
        artwork = file.read_text()
        for x, y in hits:
            before = artwork.split(f"X{x}Y{y}D03*", 1)[0]
            aperture = re.findall(r"^D(\d+)\*$", before, re.M)[-1]
            assert f"%ADD{aperture}R,1.200000X1.520000*%" in artwork, layer
    audit["plots"]["D24_land_mask_paste_mm"] = [1.2, 1.52]
    assert rows(ROOT / "orders.csv") == [{k: str(v) for k, v in row.items()} for row in lots()]
    assert json.loads((ROOT / "cost-check.json").read_text()) == summary()
    report["insert"] = audit
    report["assembly"] = {"insert": "C13", "power": "C12", "panel": "C12"}
    power = report["power_screen"]
    assert abs(power.pop("line_rail_low_V") - envelope()["c12_legacy_V"]) < 1e-6
    power["line_rail"] = envelope()
    recorded = [{k: v if k == "mode" else float(v) for k, v in r.items()} for r in rows(ROOT / "startup.csv")]
    if rerun:
        live = simulate()
        for row, ref in zip(live, recorded, strict=True):
            assert all(v == ref[k] if k == "mode" else abs(v - ref[k]) < 1e-6 for k, v in row.items())
    report["modelled_startup"] = summarize(recorded)
    report["status"] = "HOLD for D24 qualification, power, samples, factory review and delivered price"
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path)
    parser.add_argument(
        "--spice", action="store_true", help="Compare fresh ngspice output to the committed sweep"
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        out = args.review or Path(d) / "review"
        out.mkdir(exist_ok=True)
        data = verify(out, Path(d), args.spice)
        (out / "checks.json").write_text(json.dumps(data, indent=2) + "\n")
        print(json.dumps(data, indent=2))
