"""Validate the C53 Home 129k assembly and optionally package the matched review ZIP."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c52_match as match
import c53_build
import c53_dc
import verify_c52_kit as kit
from c53.precision import simulate
from c53_precision import HERE, KOA, ROOT, stage


def main(save, spice, archive, meshes, sdk):
    assert bool(archive) == bool(meshes) == bool(sdk)
    base = json.loads((ROOT / "kit.json").read_text())
    assert c53_build.generate(False) == base["power"]
    assert c53_dc.check() == base["dc"]
    result = simulate.check(spice)

    def record(name, content):
        if save:
            (HERE / name).write_bytes(content)
        assert (HERE / name).read_bytes() == content, name

    with tempfile.TemporaryDirectory() as space:
        tmp = Path(space)
        boards, files = stage(tmp)
        for name, content in files.items():
            record(name, content)
        assert match.wires(tmp, boards) == base["leads"]
        assert kit.projects(tmp, "C53") == base["projects"]
        text = " ".join(
            subprocess.check_output(["pdftotext", "-layout", tmp / "power/power.pdf", "-"], text=True).split()
        )
        assert "R43 KOA 129k 0.1%" in text and "R43 SELECT" not in text
        report = dict(
            status=kit.STATUS,
            assembly="C53 Home 129k",
            R43=KOA,
            delivered_estimate_NZD="801.52",
            projects=base["projects"],
            leads=base["leads"],
            copper_change=False,
            model=result,
            power_pcb_sha256=kit.sha((tmp / "power/power.kicad_pcb").read_bytes()),
        )
        if archive:
            report["physical"] = kit.physical(tmp, boards, meshes)
            report["firmware"] = kit.firmware(tmp, sdk, test_runtime=True)
            report["c53_candidate"] = report["firmware"].pop("c53_candidate")
            shutil.copyfile(ROOT / "firmware/README.md", tmp / "RUNTIME.md")
            assert all(report[k] == base[k] for k in ("physical", "firmware"))
            record("kit.json", (json.dumps(report, indent=2) + "\n").encode())
            for name in [
                "README.md",
                "assembly.html",
                "kit.json",
                "results.json",
                "transients.csv",
                "fast.csv",
                "power-smt.csv",
                "positions.csv",
            ]:
                shutil.copyfile(HERE / name, tmp / name)
            for name in ["screen.csv", "recharge.py", "screen.py"]:
                shutil.copyfile(ROOT.parent / "c52" / name, tmp / name)
            (tmp / "START-HERE.txt").write_text(
                kit.STATUS + "\nC53 Home 129k only. See README.md and assembly.html.\n"
            )
            kit.pack(tmp, archive)
        else:
            saved = json.loads((HERE / "kit.json").read_text())
            assert all(saved[k] == v for k, v in report.items())
        print("C53 Home 129k assembly matched.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ["save", "spice"]:
        p.add_argument("--" + name, action="store_true")
    for name in ["archive", "meshes", "sdk"]:
        p.add_argument("--" + name, type=Path)
    if not __debug__:
        p.error("Enable assertions")
    main(**vars(p.parse_args()))
