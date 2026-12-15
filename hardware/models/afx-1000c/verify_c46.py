"""C46 with C45 S2, C21 controller and unchanged C44 firmware."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c46_design as design
import c46_drills
import verify_c40
import verify_c44
import verify_c45
from c46_design import BASE, ROOT
from verify_c12 import run


def shopping(out, save):
    changes = {ref: spec[1] for ref, spec in design.CHANGES.items()}
    return verify_c44.reconcile(out, save, design, changes, "c44", "c45", "c45", 139, 439, "873.85")


def boards(out, save, spice):
    out.mkdir(parents=True)
    power, _ = verify_c40.boards(
        out, False, design=verify_c45.design, revision=verify_c45.REV, shopping=verify_c45.reconcile
    )
    audio = verify_c44.audit(out, save, spice, model=design, price=shopping, entry=("R60.1", "R542.1"))
    with tempfile.TemporaryDirectory() as folder:
        board = Path(folder) / "power"
        shutil.copytree(BASE / "c45/power", board)
        sch = board / "power.kicad_sch"
        data = sch.read_text()
        assert data.count("C44 INSERT ONLY") == 1 and data.count("C44 ONLY") == 1
        sch.write_text(
            data.replace("C44 INSERT ONLY", "C46-M1 INSERT ONLY").replace("C44 ONLY", "C46-M1 ONLY")
        )
        run(
            "kicad-cli",
            "pcb",
            "drc",
            "--schematic-parity",
            "--exit-code-violations",
            "-o",
            board / "report",
            board / "power.kicad_pcb",
        )
        run("kicad-cli", "sch", "export", "pdf", "-o", out / "power-schematic.pdf", sch)
        shutil.copy(sch, out)
    return dict(power=power, panel=verify_c40.panel(out), audio=audio)


def verify(out, save, spice):
    import c46_fault
    import c46_loss

    for script in (BASE / "c45/screen.py", ROOT / "bench.py"):
        subprocess.run(["python3", "-I", script, "--test"], check=True)
    report = boards(out, save, spice)
    report["M3_NPTH_3p2mm"] = c46_drills.check(out)
    report.update(
        status="HOLD for supply loss, dry contact timing, thermal, mixer levels, fit and audio evidence.",
        loss=c46_loss.check(save, spice),
        faults=c46_fault.verify(spice, save),
    )
    data = json.dumps(report, indent=2) + "\n"
    if save:
        (ROOT / "checks.json").write_text(data)
    assert data == (ROOT / "checks.json").read_text()
    (out / "checks.json").write_text(data)
    return report["status"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--save", action="store_true")
    p.add_argument("--spice", action="store_true")
    p.add_argument("--archive", type=Path)
    a = p.parse_args()
    if not __debug__ or a.review.exists() or (a.archive and a.archive.exists()):
        p.error("Enable assertions and choose fresh output paths")
    print(verify(a.review, a.save, a.spice))
    if a.archive:
        from c46_package import package

        package(a.review.resolve(), a.archive)
