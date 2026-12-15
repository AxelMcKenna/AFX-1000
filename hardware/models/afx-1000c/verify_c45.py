"""Recheck the C45 S2 supply, C44 fixed stereo insert and C21 controller together."""

import argparse
import json
import subprocess
from pathlib import Path

import c45_design as design
import c45_fault
import verify_c40
import verify_c44
from c45_design import BASE, ROOT

REV = "C45 S2"
INSERT = BASE / "c44"


def reconcile(out, save):
    return verify_c40.reconcile(
        out,
        save,
        root=ROOT,
        insert=INSERT,
        revision=REV,
        move={"R40": "R36", "R41": "R22"},
        prior="C40 S2",
        cost="877.25",
        tag_count=440,
        manual_count=18,
    )


def boards(out, save, spice):
    out.mkdir(parents=True)
    power, shopping = verify_c40.boards(out, save, design=design, revision=REV, shopping=reconcile)
    audio = verify_c44.audit(out, False, spice)
    assert audio["shopping"]["estimated_diy_nzd_including_gst"] == shopping["estimated_diy_nzd_including_gst"]
    verify_c40.pair(out, INSERT, "C40 S2", REV)
    panel = verify_c40.panel(out)
    return dict(power=power, shopping=shopping, panel=panel, audio=audio)


def verify(out, save, spice):
    import c45_limits

    subprocess.run(["python3", ROOT / "screen.py", "--test"], check=True)
    report = boards(out, save, spice)
    report.update(
        status="HOLD for fault heating, shutdown, contact transfer, mixer limits, fit and audio evidence.",
        limits=c45_limits.check(save),
        faults=c45_fault.verify(spice, save),
    )
    if spice:
        import c45_decay

        c45_decay.verify()
    data = json.dumps(report, indent=2) + "\n"
    if save:
        (ROOT / "checks.json").write_text(data)
    assert (ROOT / "checks.json").read_text() == data
    (out / "checks.json").write_text(data)
    return report["status"]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", required=True, type=Path)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--save", action="store_true")
    p.add_argument("--archive", type=Path)
    a = p.parse_args()
    if not __debug__ or a.review.exists() or (a.archive and a.archive.exists()):
        p.error("Enable assertions and choose fresh output paths")
    print(verify(a.review, a.save, a.spice))
    if a.archive:
        from c45_package import package

        package(a.review.resolve(), a.archive)
