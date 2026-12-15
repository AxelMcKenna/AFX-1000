"""Audit a C47B evaluation set against the C46-M1 baseline without overwriting it."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c44_signal
import c46_dc
import c46_drills
import c47_card
import c47_design as design
import c47_ports
import c47_stress
import verify_c38
import verify_c40
import verify_c44
import verify_c46
from c37_shop import index
from c47_design import BASE, REFS, ROOT
from verify_c12 import run


def shopping(out, save):
    return verify_c44.reconcile(
        out,
        save,
        design,
        dict.fromkeys(REFS, "1738997"),
        "c46",
        "c46",
        "c46",
        142,
        442,
        "873.85",
        power_pose=index(out.parent / "power-orientation.csv", "ref"),
        power_revision="C45B S2",
    )


def paired_power(out, save):
    power = verify_c46.power(out, False)
    # Keep the C45B native data and change only the two pairing captions in
    # the review copy. Recheck the exported drawing with that exact pairing.
    with tempfile.TemporaryDirectory() as folder:
        paired = Path(folder) / "power"
        shutil.copytree(BASE / "c46/power", paired, ignore=shutil.ignore_patterns("*.kicad_prl"))
        f = paired / "power.kicad_sch"
        text = f.read_text()
        assert text.count("C46-M1") == 2
        f.write_text(text.replace("C46-M1", "C47B"))
        if save:
            shutil.copy(f, ROOT / "power.kicad_sch")
        assert (ROOT / "power.kicad_sch").read_bytes() == f.read_bytes()
        run("kicad-cli", "sch", "erc", "--exit-code-violations", "-o", paired / "erc", f)
        run(
            "kicad-cli",
            "pcb",
            "drc",
            "--schematic-parity",
            "--exit-code-violations",
            "-o",
            paired / "drc",
            paired / "power.kicad_pcb",
        )
        run("kicad-cli", "sch", "export", "pdf", "-o", out / "power-schematic.pdf", f)
    return power


def verify(out, save, mesh):
    out.mkdir(parents=True)
    power = paired_power(out, save)
    panel = verify_c40.panel(out)
    insert = out / "insert"
    insert.mkdir()
    with tempfile.TemporaryDirectory() as folder:
        audio, feedback, plots, pins = verify_c38.audit_insert(
            insert, Path(folder), design, save, entry=("R60.1", "R542.1")
        )
    baseline = {x["ref"]: x for x in design.old.contract()}
    parts = {x["ref"]: x for x in design.contract()}
    assert parts.keys() == pins.keys() == baseline.keys() | set(REFS)
    for ref in baseline.keys() - set(REFS):
        assert parts[ref]["pins"] == baseline[ref]["pins"] and parts[ref]["part"] == baseline[ref]["part"]
    c44_signal.population(design.old.ROOT)
    shop = shopping(insert, save)
    c47_card.check(save)
    subprocess.run(["python3", "-I", ROOT / "bench.py", "--test"], check=True)
    if mesh:
        data = c46_dc.extract(c47_ports, "--c47")
        if save:
            (ROOT / "copper.json").write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
        assert data == json.loads((ROOT / "copper.json").read_text())
    report = dict(
        status="HOLD for thermal, assembly, contact, supply, mixer and audio evidence.",
        insert=audio,
        plots=plots,
        power=power,
        panel=panel,
        feedback=feedback,
        shopping=shop,
        M3_NPTH_3p2mm=c46_drills.check(out),
        faults=c47_stress.check(save),
        distribution=c46_dc.check(save, ROOT, c47_ports),
    )
    result = json.dumps(report, indent=2) + "\n"
    if save:
        (ROOT / "checks.json").write_text(result)
    assert result == (ROOT / "checks.json").read_text()
    (out / "checks.json").write_text(result)
    return report["status"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--save", action="store_true")
    p.add_argument("--mesh", action="store_true")
    p.add_argument("--archive", type=Path)
    a = p.parse_args()
    if not __debug__ or a.review.exists() or (a.archive and a.archive.exists()):
        p.error("Enable assertions and select fresh output paths")
    print(verify(a.review.resolve(), a.save, a.mesh))
    if a.archive:
        import verify_c47_fit
        from c47_package import assemble

        verify_c47_fit.verify(a.review.resolve() / "C47B-TRIAL.zip")
        assemble(a.review.resolve(), a.archive)
