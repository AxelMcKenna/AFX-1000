"""Rebuild an internally consistent C14 review package and repeat earlier regressions."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

import verify_c13 as previous
from c14_design import BOARDS, ROOT, contract, lots, summary
from c14_power import power
from c14_spice import simulate, summarize
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import flashes, plots, run


def same_artwork(old, new):
    def payload(data):
        return [line for line in data.splitlines() if b"CreationDate" not in line and b" date " not in line]

    with ZipFile(old) as a, ZipFile(new) as b:
        assert sorted(a.namelist()) == sorted(b.namelist())
        differences = [
            p
            for p in a.namelist()
            if p.endswith((".gbr", ".drl")) and payload(a.read(p)) != payload(b.read(p))
        ]
        assert differences == ["power-F_Silkscreen.gbr"], differences


def verify(out, tmp, rerun):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use Python without optimisation and an empty output folder")
    base = tmp / "prior"
    base.mkdir()
    baseline = base / "review"
    baseline.mkdir()
    report = previous.verify(baseline, base, False)
    assert json.loads(json.dumps(report)) == json.loads((previous.ROOT / "checks.json").read_text())
    for entry in baseline.iterdir():
        if entry.name.startswith(("panel-", "owner-", "factory-")):
            shutil.move(entry, out / entry.name)
    audit = json.loads(
        subprocess.check_output(["/usr/bin/python3", ROOT.parent / "c14_inspect.py", tmp], text=True)
    )
    boards = {}
    for name, src in BOARDS.items():
        directory = ROOT / src.name
        boards[name], pins = check(directory, name, contract(name), tmp)
        for p in json.loads((src / "components.json").read_text()):
            assert next(q for q in contract(name) if q["ref"] == p["ref"])["pins"] == p["pins"]
        shutil.copy(tmp / (name + "-orientation.csv"), out)
        shutil.copy(directory / "bom.csv", out / (name + "-parts.csv"))
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / (name + "-schematic.pdf"),
            directory / (name + ".kicad_sch"),
        )
        result = audit[name]
        result["plots"] = plots(tmp, out, name, directory / (name + ".kicad_pcb"))
        if name == "power":
            file = "power-plots-REVIEW.zip"
            same_artwork(baseline / file, out / file)
            result["same_fabrication_except_front_silk"] = True
        else:
            assert pins["R59"] == {"1": "A24", "2": "V24_SENSE"}
            assert pins["R53"]["2"] == pins["U33"]["5"] == pins["R54"]["1"] == "V24_SENSE"
            assert pins["D24"]["1"] == pins["C54"]["1"] == "A24"
            for layer in ("F_Cu", "F_Paste", "F_Mask"):
                marks = flashes(tmp / name / f"insert-{layer}.gbr")
                for x, y in [
                    (61175000, -73750000),
                    (62825000, -73750000),
                    (58840000, -11000000),
                    (63160000, -11000000),
                ]:
                    assert marks.count((x, y)) == 1
            assert result["plots"]["round_plated"] == 253 and result["placements"] == 112
        report[name] = result
    assert rows(ROOT / "orders.csv") == [{k: str(v) for k, v in row.items()} for row in lots()]
    cost = summary()
    assert json.loads((ROOT / "cost-check.json").read_text()) == cost
    assert {r["group"]: float(r["estimated_nzd"]) for r in rows(ROOT / "quote.csv")} == cost["by_group"]
    report["estimated_nzd"] = cost["total"]
    report["assembly"] = {"insert": "C14", "power": "C14", "panel": "C12"}
    report["power_screen"].update(power(boards))
    saved = [{k: v if k == "mode" else float(v) for k, v in r.items()} for r in rows(ROOT / "startup.csv")]
    if rerun:
        for row, ref in zip(simulate(), saved, strict=True):
            assert all(v == ref[k] if k == "mode" else abs(v - ref[k]) < 1e-6 for k, v in row.items())
    report["modelled_startup"] = summarize(saved)
    assert report["modelled_startup"]["max_power_limited_s"] < report["power_screen"]["filter_min_screen_s"]
    report["status"] = "HOLD for samples, electrical and bypass tests, factory review and delivered price"
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--spice", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        out = args.review or Path(d) / "review"
        out.mkdir(exist_ok=True)
        data = verify(out, Path(d), args.spice)
        output = json.dumps(data, indent=2) + "\n"
        (out / "checks.json").write_text(output)
        print(output, end="")
