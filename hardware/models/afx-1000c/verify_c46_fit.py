"""Check the C46-M1 chassis, print pack and unpowered harness stand-ins."""

import argparse
import csv
import io
import json
import tempfile
from pathlib import Path

import verify_c42_fit as base
from c46_blanks import ROOT, fit_blanks
from c46_design import PCB_REVISION

DOC = ROOT / "mechanical"


def audit(folder, model=ROOT, revision=PCB_REVISION):
    files = base.audit(folder, model)
    mounts = list(csv.DictReader(io.StringIO(files["mounts.csv"])))
    rows, files["trial.svg"], trial = fit_blanks(folder, mounts, model)
    files["trial.svg"] = files["trial.svg"].replace("C46-M1", revision)
    report = json.loads(files["fit.json"])
    report["trial_plates"] = trial
    inventory = list(csv.DictReader(io.StringIO(files["print.csv"]))) + rows
    assert len(inventory) == len(list(folder.glob("*.stl"))) == 26
    totals = {k: sum(int(r[k]) for r in inventory) for k in ["trial", "additional", "installed"]}
    assert totals == dict(trial=18, additional=50, installed=57)
    grams = sum(
        base.mesh(folder / (r["name"] + ".stl")).volume() * 0.00124 * (int(r["trial"]) + int(r["additional"]))
        for r in inventory
    )
    assert grams * 1.2 < 1000
    report["printing"] = dict(
        models=len(inventory),
        pieces=totals["trial"] + totals["additional"],
        **totals,
        solid_pla_g=round(grams, 1),
        with_20_percent_g=round(grams * 1.2, 1),
    )
    files["print.csv"] = base.table(inventory)
    files["fit.json"] = json.dumps(report, indent=2) + "\n"
    for name in ("harness.html", "wiring.html"):
        files[name] = (base.BASE / "c37" / name).read_text().replace("C37", revision)
    return files


def verify(archive=None, save=False):
    if not __debug__ or (archive and archive.exists()):
        raise ValueError("Enable assertions and use an unused archive path")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name, text in audit(folder).items():
            if save:
                (DOC / name).write_text(text)
            assert (DOC / name).read_text() == text, name
        if archive:
            package(folder, archive)


def package(folder, archive):
    base.pack(
        folder,
        archive,
        doc=DOC,
        revision=PCB_REVISION + " + C45B",
        extras={
            "display.md": DOC / "display.md",
            "trial.svg": DOC / "trial.svg",
            "assembly.html": ROOT / "assembly.html",
            "harness.html": DOC / "harness.html",
            "wiring.html": DOC / "wiring.html",
            "wires.csv": base.BASE / "c33/wires.csv",
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path)
    p.add_argument("--save", action="store_true")
    args = p.parse_args()
    verify(args.archive, args.save)
    print("C46-M1 chassis and trial checks passed. Unpowered trial only.")
