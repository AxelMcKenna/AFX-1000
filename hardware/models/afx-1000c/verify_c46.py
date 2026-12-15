"""C46 with C45B S2, C21 controller and unchanged C44 firmware."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c31_probes
import c45_design
import c46_design as design
import c46_drills
import verify_c40
import verify_c44
from c37_shop import artwork, index, table
from c46_design import BASE, ROOT
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import plots, run

REV = "C45B S2"


def shopping(out, save):
    changes = {ref: spec[1] for ref, spec in design.CHANGES.items()}
    return verify_c44.reconcile(
        out,
        save,
        design,
        changes,
        "c44",
        "c45",
        "c46",
        139,
        439,
        "873.85",
        power_pose=index(out.parent / "power-orientation.csv", "ref"),
        power_revision=REV,
    )


def power(out, save):
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        report = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c46_power.py", tmp]))
        check(design.POWER, "power", c45_design.contract(), tmp)
        for test in ("erc", "drc"):
            data = json.loads((tmp / test).read_text())
            assert not any(
                data[key] for key in ("violations", "unconnected_items", "schematic_parity") if key in data
            )
        shutil.copy(tmp / "power-orientation.csv", out)
        report["plots"] = plots(tmp, out, "power", design.POWER / "power.kicad_pcb")
        run(
            "kicad-cli",
            "sch",
            "export",
            "pdf",
            "-o",
            out / "power-schematic.pdf",
            design.POWER / "power.kicad_sch",
        )
    pose = index(out / "power-orientation.csv", "ref")
    paste = artwork(out / "power-plots-REVIEW.zip", "W", pose)
    assert len(paste) == 100
    for filename in ("power-positions.csv", "power-bom.csv"):
        entries = rows(BASE / "c45" / filename)
        for row in entries:
            assert row["revision"] == "C45 S2"
            row["revision"] = REV
        if filename == "power-positions.csv":
            assert {r["ref"] for r in entries} == paste.keys()
            for r in entries:
                pos = pose[r["ref"]]
                assert r["side"] == "Top" and pos["side"] == "F.Cu"
                assert r["kicad_deg"] == pos["rotation"] and r["marked_pad"] == pos["marked_pad"]
                assert all(
                    r[field + "_mm"] == pos[field] for field in ("origin_x", "origin_y", "pad_x", "pad_y")
                )
                assert int(r["paste_flashes"]) == len(paste[r["ref"]])
        table(ROOT / filename, entries, save)
    return report


def boards(out, save, spice):
    out.mkdir(parents=True)
    supply = power(out, save)
    audio = verify_c44.audit(out, save, spice, model=design, price=shopping, entry=("R60.1", "R542.1"))
    for name, card in (
        ("monitor.svg", c31_probes.draw(ROOT, REV, monitor=True)),
        ("thermal.svg", c31_probes.draw(ROOT, design.PCB_REVISION, thermal=True)),
    ):
        if save:
            (ROOT / name).write_text(card)
        assert card == (ROOT / name).read_text()
    owner = [r for r in rows(ROOT / "non-smt.csv") if r["board"] == "W"]
    assert len(owner) == 7 and {r["ref"] for r in owner} == {"A1", "C7", "C8", "J24", "J3", "J4", "SW1"}
    return dict(power=supply, panel=verify_c40.panel(out), audio=audio)


def verify(out, save, spice):
    import c46_dc
    import c46_fault
    import c46_heat
    import c46_loss

    for script in (BASE / "c45/screen.py", ROOT / "bench.py", ROOT / "scan.py"):
        subprocess.run(["python3", "-I", script, "--test"], check=True)
    report = boards(out, save, spice)
    report["M3_NPTH_3p2mm"] = c46_drills.check(out)
    report.update(
        status="HOLD for supply loss, dry contact timing, thermal, mixer levels, fit and audio evidence.",
        distribution=c46_dc.check(save),
        relay_heat=c46_heat.check(save),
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
