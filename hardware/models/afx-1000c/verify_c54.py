"""Audit the C54 stack, optionally rechecking the matched firmware and fit archive."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import c52_match as match
import c54_build as build
import c54_dc
import c54_placement
import verify_c52_kit as kit
from c53.startup.stage import gate

ROOT = build.ROOT
BASE = ROOT.parent


def main(save, mesh, startup, sdk, meshes, archive):
    if not __debug__ or not (bool(meshes) == bool(sdk) == bool(archive)):
        raise ValueError("Enable assertions. Supply --meshes, --sdk and --archive together.")
    if archive and archive.exists():
        raise FileExistsError(archive)
    if mesh:
        c54_dc.extract(save)
    if startup:
        subprocess.run([sys.executable, "-m", "c53.startup.stage.verify", "--spice"], cwd=BASE, check=True)
    power = build.generate(save)
    dc = c54_dc.check(save)
    timing = match.rows(gate.HERE / "summary.csv")
    runs = [r for r in timing if r["mode"] == "REG_EN"]
    assert [r["step_us"] for r in runs] == ["1", "2"]
    assert all(r["cases"] == "6144" and r["stalls"] == r["dips"] == "0" for r in runs)
    assert gate.gate(False, False) == json.loads((gate.HERE / "results.json").read_text())["enable"]

    def record(name, data):
        if save:
            (ROOT / name).write_bytes(data)
        assert (ROOT / name).read_bytes() == data, name

    with tempfile.TemporaryDirectory() as space:
        tmp = Path(space)
        match.stage(tmp, ROOT)
        boards = match.populate(tmp, ROOT)
        old = json.JSONDecoder().raw_decode(
            (BASE / "c53/precision/assembly.html").read_text().split("const boards=")[1]
        )[0]
        for key, reference in zip("AWP", old, strict=True):
            for ref, p in reference["parts"].items():
                new = boards[key]["parts"][ref]
                if key == "W" and ref == "J4":
                    assert p["pads"][0][-1] == "STAR5"
                    p["pads"][0][-1] = "VIN_SEED"
                for field in ("origin", "angle", "footprint", "pads", "value"):
                    assert new[field] == p[field], (key, ref, field)
        assert len(boards["W"]["parts"]) == 117
        w = boards["W"]["parts"]
        assert w["U19"]["order"] == build.U and w["C41"]["order"] == build.C
        assert w["U6"]["order"] == build.shop.ALIAS and w["R43"]["order"] == "RN73H2ATTD1293B25"
        text = (
            match.locator(boards)
            .replace("C53 Home", "C54 Home")
            .replace("C53 S2", "C54 S2")
            .replace("W.R43 · Select", "W.R43 · 129k")
        )
        text = text.replace(
            '<button data-jump="W.U18">',
            '<button data-jump="W.U19">W.U19 · Seed power</button><button data-jump="W.U18">',
        ).replace("jump('W.R42');", "jump('W.U19');")
        assert "jump('W.U19')" in text and "W.R43 · 129k" in text
        record("assembly.html", text.encode())
        record("placement.svg", c54_placement.diagram(w))
        for file in ["non-smt.csv", "harness.html", "wiring.html"]:
            record(file, (tmp / file).read_bytes())
        report = dict(
            status=kit.STATUS,
            assembly="C54 Home",
            power=power,
            dc=dc,
            shared_enable=runs,
            leads=match.wires(tmp, boards),
            projects=kit.projects(tmp, "C54"),
            power_pcb_sha256=kit.sha((tmp / "power/power.kicad_pcb").read_bytes()),
        )
        schematic = " ".join(
            subprocess.check_output(["pdftotext", "-layout", tmp / "power/power.pdf", "-"], text=True).split()
        )
        assert all(n in schematic for n in ["R43 KOA 129k", "TPS22953DQCR", "VIN_SEED", "SEED_CT"])
        if archive:
            base = json.loads((BASE / "c53/precision/kit.json").read_text())
            report["physical"] = kit.physical(tmp, boards, meshes)
            fw = kit.firmware(tmp, sdk, test_runtime=True)
            report["c53_candidate"] = fw.pop("c53_candidate")
            report["firmware"] = fw
            for name in ("physical", "firmware", "c53_candidate"):
                assert report[name] == base[name], name
            record("kit.json", (json.dumps(report, indent=2) + "\n").encode())
            for name in (
                "README.md",
                "kit.json",
                "assembly.html",
                "mouser.csv",
                "estimate.csv",
                "overlap.csv",
                "placement.svg",
                "power-smt.csv",
                "positions.csv",
            ):
                shutil.copyfile(ROOT / name, tmp / name)
            shutil.copyfile(BASE / "c53/firmware/README.md", tmp / "RUNTIME.md")
            shutil.copyfile(BASE / "c53/cord/trial.pdf", tmp / "fit/cord-trial.pdf")
            (tmp / "START-HERE.txt").write_text(
                kit.STATUS + "\nC54 Home only. Read README.md. Do not bridge W.J4.1 and W.J4.3.\n"
            )
            kit.pack(tmp, archive)
        else:
            saved = json.loads((ROOT / "kit.json").read_text())
            for name, entry in report.items():
                assert saved[name] == entry, name
        print("Verified C54 Home. Engineering hold.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for option in ("save", "mesh", "startup"):
        p.add_argument("--" + option, action="store_true")
    for option in ("sdk", "meshes", "archive"):
        p.add_argument("--" + option, type=Path)
    main(**vars(p.parse_args()))
