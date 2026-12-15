"""Build the matched C48B offline review. Exclude legacy cable assembly instructions."""

import subprocess

from c40_package import checked_zip, drawings, tracked
from c46_drills import check
from c46_package import resolve_links
from c48_design import ROOT

START = b"""AFX-1000C C48B evaluation. Hold fabrication, orders, flashing and powered use.
Read c48/README.md. Run sha256sum -c SHA256SUMS in the extracted folder.
P - C48B controller. Fit C26 on the board only. NEVER put a second part on the cable.
A - C47B insert. The review schematic includes the C48B pairing caption.
Use c48/orders.csv for the whole unit. c47/orders.csv is the identical file for legacy
part links in the insert schematic. Count those quantities only once.
W - C45B S2 power. Use the C47B captioned schematic included with its PCB.
Use the revised keycap.stl, knob.stl and dial.stl. Read c48/KEYS.md and c48/ROTARY.md.
Check two buttons in the loose fixture with review/keys.pdf.
Try the four loose selectors with review/selectors.pdf and the two switch gauges.
Use review/polarity.pdf and review/bundle.pdf with the loose gauges in review/trial/stl.
See c48/service.md and review/foil.pdf before a prototype quotation.
See c48/SUPPLY.md and review/supply.pdf before assuming the adapter meets the board limits.
See c48/POWER.md and review/power.pdf for the calculated display currents.
See c48/LOSS.md and review/loss.pdf for the paired insert-loss traces.
Install no trial pieces on a PCB. No manufacturing release or firmware binary enclosed.
"""


def assemble(out, archive, *, home=False, nz=False):
    assert not nz or home
    files = tracked(
        [
            "c48/",
            ":(glob)c48_*.py",
            "verify_c48.py",
            "c47/audio/",
            "c47/insert-*.csv",
            "c47/shared-lots.csv",
            "c47/bench.py",
            "c47/thermal.csv",
            "c47/bank.csv",
            "c47/relays.svg",
            "c47/probes.svg",
            "c47/power.kicad_sch",
            "c47/mechanical/leads.*",
            "c47/mechanical/mounts.csv",
            "c46/power/",
            "c46/power-*.csv",
            "c46/monitor.svg",
            "c46/operating.*",
            "c46/bench.py",
            "c46/thermal.py",
            "c46/scan.py",
            "c46/scan.csv",
            "c21/copper.json",
            "c45/screen.*",
            "c45/service.csv",
            "c44/input.svg",
            "c44/bench.py",
            "c44/pickup.csv",
            "c44/pads.csv",
            "c44/firmware/",
            "c44/sources.csv",
            "c44/noise.csv",
            "c38/pickup.*",
            "c38/ranges.*",
            "c37/tones.py",
            "c12/bench.py",
            "c33/wires.csv",
            "c32/dropout.py",
        ]
    )
    assert not any(name.startswith("c48h/") for name in files)
    check(out)
    assert files["c48/checks.json"] == (out / "checks.json").read_bytes()
    for name, source, old, new in [
        ("c46/power/power.kicad_sch", "c47/power.kicad_sch", b"C46-M1", b"C47B"),
        ("c47/audio/insert.kicad_sch", "c48/insert.kicad_sch", b"C21 PANEL", b"C48B PANEL"),
    ]:
        match = files.pop(source)
        assert new in match and files[name].replace(old, new) == match
        files[name] = match
    # Three unchanged insert part fields point to the old order pathname.
    # Satisfy them with the same C48B quantities, never the inline capacitor list.
    assert files["c47/audio/insert.kicad_sch"].count(b"See c47/orders.csv") == 3
    files["c47/orders.csv"] = files["c48/orders.csv"]
    for stem in ["polarity", "bundle", "power", "supply", "loss", "foil", "selectors", "rotary", "keys"]:
        subprocess.run(["inkscape", ROOT / (stem + ".svg"), "-o", out / (stem + ".pdf")], check=True)
    for item in out.rglob("*"):
        if item.is_file():
            files["review/" + item.relative_to(out).as_posix()] = item.read_bytes()
    for name in ("switchPlate", "switchDeck", "slide", "dry"):
        part = name + ".stl"
        assert files.pop("c48/selector-fit/" + part) == files["review/trial/stl/" + part]
    files["c48/SELECTORS.md"] = files["c48/SELECTORS.md"].replace(
        b"](selector-fit/", b"](../review/trial/stl/"
    )
    for part in ("knob.stl", "dial.stl"):
        assert files.pop("c48/rotary/" + part) == files["review/trial/stl/" + part]
    files["c48/ROTARY.md"] = files["c48/ROTARY.md"].replace(b"](rotary/", b"](../review/trial/stl/")
    for part in ("keycap.stl", "keyPlate.stl", "keyDeck.stl"):
        assert files.pop("c48/key-fit/" + part) == files["review/trial/stl/" + part]
    files["c48/KEYS.md"] = files["c48/KEYS.md"].replace(b"](key-fit/", b"](../review/trial/stl/")
    assert len([n for n in files if n.endswith(".stl")]) == 37
    assert b"Cable capacitor" not in files["c48/assembly.html"]
    for name in ["positions.csv", "assembly-bom.csv"]:
        assert files["c48/controller/" + name] == files["review/factory-163/" + name]
    drawings(files, out, "c47", "c46", controller="c48/controller")
    files["c48/README.md"] = files["c48/README.md"].replace(
        b"](insert.kicad_sch)", b"](../c47/audio/insert.kicad_sch)"
    )
    resolve_links(files, "c48/README.md")
    resolve_links(files, "c48/POWER.md")
    resolve_links(files, "c48/SUPPLY.md")
    resolve_links(files, "c48/LOSS.md")
    resolve_links(files, "c48/service.md")

    files["START-HERE.txt"] = START
    tests = (
        "c47/bench.py",
        "c45/screen.py",
        "c46/scan.py",
        "c32/dropout.py",
        "c48/loss_test.py",
        "c48/adapter.py",
    )
    if home:
        from home_c48 import apply_home

        apply_home(files)
        tests += ("c48h/qualify.py",)
    if nz:
        from nz_c48 import apply_nz

        apply_nz(files)
    checked_zip(archive, files, tests, "c45")
