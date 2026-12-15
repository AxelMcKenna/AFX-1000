"""Review the routed C37 supply and H1 insert with the C21 panel and C33 firmware."""

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import c29_probes
import c31_probes
import c34_feedback
import c36_build
import c36_dc
import c37_design
import c37_fault
import c37_plots
import c37_window
import verify_c36
from c37_design import BASE, ROOT
from verify_c07 import check
from verify_c10 import rows
from verify_c12 import plots, run
from verify_c22 import inspect_plots, quote_checks
from verify_c33 import artwork


def drawings(save=False):
    cards = {
        name: (BASE / "c36" / name).read_text().replace("C36", "C37")
        for name in ("wiring.html", "harness.html", "fit-record.html", "reservoirs.svg")
    }
    cards.update(
        {
            "monitor.svg": c31_probes.draw(ROOT, "C37B", monitor=True),
            "probes.svg": c29_probes.guide(False, ROOT).replace("C29", "C37B"),
            "protection.svg": c29_probes.guide(True, ROOT).replace("C29", "C37B"),
        }
    )
    for name in ("relay", "gates", "feedback"):
        cards[name + ".svg"] = c31_probes.draw(ROOT, "C37", name == "gates", name == "feedback")
    for name, body in cards.items():
        if save:
            (ROOT / name).write_text(body)
        assert (ROOT / name).read_text() == body, name


def boards(out, old, tmp):
    carrier = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c37_inspect.py", tmp]))
    audio = carrier.pop("insert")
    inspect_plots(ROOT, c37_design.contract(), carrier, tmp, out)
    insert = c37_design.AUDIO
    parts, pins = check(insert, "insert", c37_design.stereo(), tmp)
    audio["feedback"] = c34_feedback.check(parts, pins, h1=True)
    assert parts["K1"].findtext("value") == "G5V-2-H1 DC5"
    shutil.copy(tmp / "insert-orientation.csv", out)
    shutil.copy(insert / "bom.csv", out / "insert-parts.csv")
    audio["plots"] = plots(tmp, out, "insert", insert / "insert.kicad_pcb", insert_layers=2)
    run(
        "kicad-cli", "sch", "export", "pdf", "-o", out / "insert-schematic.pdf", insert / "insert.kicad_sch"
    )
    for name, report, changes in [
        ("power", carrier, {"R39": "0.040R 1%", "R40": "180k 1%", "R41": "4.99k 0.1%"}),
        ("insert", audio, {"K1": "G5V-2-H1 DC5"}),
    ]:
        file = name + "-orientation.csv"
        prior = rows(old / file)
        for row in prior:
            if row["ref"] in changes:
                row["value"] = changes[row["ref"]]
        if name == "power":
            r39 = next(r for r in prior if r["ref"] == "R39")
            assert r39["pad_x"] == "44.985"
            r39["pad_x"] = "45.24"
        assert prior == rows(out / file)
        if name == "power":
            report["artwork"] = c37_plots.check(old, out)
        else:
            report["same_artwork"] = artwork(old, out, name)
    return carrier, audio


def shunt(supply):
    # Vishay 30100, component including terminals. The pickup values are two
    # point-contact estimates at 50 C, not guaranteed solder or drift limits.
    low, high = supply["pickup_mOhm"]
    drift = 75e-6 * 25
    limits = [40 * 0.99 * (1 - drift), 40 * 1.01 * (1 + drift)]
    total = limits[0] + low, limits[1] + high
    assert 38 < total[0] < total[1] < 41.5
    return dict(
        component_mOhm=[round(v, 5) for v in limits],
        estimated_with_pickup_mOhm=[round(v, 5) for v in total],
        remaining_upper_mOhm=round(41.5 - total[1], 5),
        required_installed_mOhm=[38, 41.5],
    )


def export(out, old, spice=False, mesh=False):
    previous = BASE / "c36/checks.json"
    assert previous.read_bytes() == (old / "checks.json").read_bytes()
    parent = json.loads(previous.read_text())
    drawings()
    subprocess.run(["python3", ROOT / "screen.py", "--test"], check=True)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        carrier, audio = boards(out, old, tmp)
        for f in old.iterdir():
            if f.name == "factory-163":
                shutil.copytree(f, out / f.name)
            elif f.is_file() and f.name.startswith("panel-"):
                shutil.copy(f, out)
        supply = c36_dc.check(h1=True, mesh=mesh)
        result = dict(
            status=parent["status"],
            assembly=parent["assembly"] | {"power": "C37B", "insert": "C37"},
            baseline="c36/checks.json",
            baseline_sha256=hashlib.sha256(previous.read_bytes()).hexdigest(),
            power=carrier,
            insert=audio,
            wire_count=parent["wire_count"],
            supply=supply,
            shunt=shunt(supply),
            fault=c37_fault.check(spice),
            screened_window=c37_window.check(spice),
            order=c36_build.generate(root=ROOT, revision="C37"),
            quote_tests_passed=quote_checks(tmp, ROOT),
        )
        (out / "checks.json").write_text(json.dumps(result, indent=2) + "\n")
        return result


def verify(out, spice=False, mesh=False):
    if not __debug__ or any(out.iterdir()):
        raise ValueError("Use a new review directory and enable assertions")
    with tempfile.TemporaryDirectory() as d:
        old = Path(d)
        verify_c36.verify(old, spice, mesh)
        return export(out, old, spice, mesh)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", type=Path, required=True)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--mesh", action="store_true")
    a = p.parse_args()
    a.review.mkdir(exist_ok=True)
    print(verify(a.review, a.spice, a.mesh)["status"])
