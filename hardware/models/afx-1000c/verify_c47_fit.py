"""Build the C47B unpowered trial kit directly from the current assembly and native boards."""

import argparse
import csv
import io
import json
import tempfile
from pathlib import Path

import c47_leads
import c47_plug_card
import c47_plugs
import c47_rca
import verify_c46_fit as trial
from c47_design import BASE, PCB_REVISION, ROOT

DOC = ROOT / "mechanical"


def audit(folder):
    files = trial.audit(folder, ROOT, PCB_REVISION)
    # The C47B jacket model relies on the same plate offsets and stand-ins.
    # Verify that the new board keeps the previously checked mounting and harness geometry.
    for name in ("mounts.csv", "reach.csv", "print.csv"):
        assert files[name] == (trial.DOC / name).read_text()
    files["leads.csv"] = c47_rca.check(folder)
    files["leads.svg"] = c47_leads.drawing()
    files["display.md"] = (trial.DOC / "display.md").read_text()
    report = json.loads(files["fit.json"])
    blocks, turns, service, bundle = c47_plugs.check(folder, files)
    files["bundle.csv"] = trial.base.table(bundle)
    files["bundle.svg"] = c47_plug_card.bundle_drawing(bundle)
    report["cord_study"] = dict(
        poses=len(bundle),
        length_offsets_mm=[-0.5, 0, 0.5],
        min_sampled_gap_lower_mm=min(r["min_sampled_gap_lower_mm"] for r in bundle),
        scope="Alternative J4 cord lengths only. No change to wire order. No proof of flex or tap clearance on hardware.",
    )
    files["exits.csv"] = trial.base.table(turns)
    files["service.csv"] = trial.base.table(service)
    files["plugs.svg"] = c47_plug_card.drawing(blocks, turns, service)
    inventory = list(csv.DictReader(io.StringIO(files["print.csv"]))) + blocks
    files["print.csv"] = trial.base.table(inventory)
    assert len(inventory) == len(list(folder.glob("*.stl"))) == 32
    totals = {k: sum(int(row[k]) for row in inventory) for k in ("trial", "additional", "installed")}
    assert totals == dict(trial=24, additional=50, installed=57)
    grams = sum(
        trial.base.mesh(folder / (row["name"] + ".stl")).volume()
        * 0.00124
        * (int(row["trial"]) + int(row["additional"]))
        for row in inventory
    )
    assert grams * 1.2 < 1000
    report["printing"] = dict(
        models=len(inventory),
        pieces=totals["trial"] + totals["additional"],
        **totals,
        solid_pla_g=round(grams, 1),
        with_20_percent_g=round(grams * 1.2, 1),
    )
    report["plugs"] = dict(
        blocks=len(blocks),
        conductors=len(turns),
        parallel_lift_mm=c47_plugs.LIFT,
        radius_mm=c47_plugs.R,
        smallest_balance_after_first_turn_mm=min(t["raised_balance_mm"] for t in turns),
        pin1_least_diagonal_balance_mm=min(t["balance_mm"] for t in service),
        pin1_least_square_balance_mm=min(t["square_balance_mm"] for t in service),
        scope="First turns only. Nine dressing estimates for J4.1. Check real restraint, wire data and service motion.",
    )
    report["rear_leads"] = dict(
        jackets=4,
        diameter_limit_mm=2.5,
        bend_radius_mm=c47_rca.RADIUS,
        jacket_top_centre_z_mm=c47_rca.HIGH,
        jacket_start_z_mm=c47_rca.START,
        right_output_1mm_late_slide_post_reserve_mm=1.5,
        entry_drop_mm=30,
        slide_mm=10.1,
        scope="Jackets between splits, bare tray during entry, stand-ins at closure. No wire or strain model at terminations.",
    )
    files["fit.json"] = json.dumps(report, indent=2) + "\n"
    return files


def verify(archive=None, save=False):
    if not __debug__ or (archive and archive.exists()):
        raise ValueError("Enable assertions and use a new archive name")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        files = audit(folder)
        for name, content in files.items():
            if save:
                (DOC / name).write_text(content)
            assert (DOC / name).read_text() == content, name
        if archive:
            extras = {
                name: DOC / name
                for name in (
                    "trial.svg",
                    "display.md",
                    "harness.html",
                    "wiring.html",
                    "exits.csv",
                    "service.csv",
                    "plugs.svg",
                    "bundle.svg",
                    "bundle.csv",
                    "leads.csv",
                    "leads.svg",
                )
            }
            extras.update({"assembly.html": ROOT / "assembly.html", "wires.csv": BASE / "c33/wires.csv"})
            trial.base.pack(folder, archive, doc=DOC, revision=PCB_REVISION + " + C45B", extras=extras)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path)
    p.add_argument("--save", action="store_true")
    args = p.parse_args()
    verify(args.archive, args.save)
    print("C47B mechanical checks passed. Unpowered trial only.")
