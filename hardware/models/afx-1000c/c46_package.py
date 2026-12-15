"""Export one C46/C45B/C21 set, matching both schematic captions."""

import os
import re
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from c40_package import BASE, GITHUB, checked_zip, drawings, tracked
from c46_drills import check

START = b"""AFX-1000C C46-M1 review only. HOLD orders, fabrication, flashing and powered use.
Read c46/README.md and open c46/assembly.html. Use c46/orders.csv and c46/non-smt.csv.
A - C46-M1 stereo insert with four 3.2 mm mounting holes. Use c46/audio and c46/insert-*.csv. PROFILE=c44 only.
W - C45B POWER S2. Use c46/power, c46/power-*.csv and c45/service.csv.
P - C21 controller. Use c21/controller and review/factory-163.
Match the C45B marking on the power board and the trial map. Wiring drawings cover connectors only.
Never submit the review plots for fabrication. No binary is included.
Start with c46/mechanical/README.md. Print registration.pdf there at actual size.
Use the trial column of print.csv first. The four trial plates are disposable.
Run sha256sum -c SHA256SUMS before editing any sheet.
Run python3 c46/bench.py --test and python3 c45/screen.py --test.
For the five-sheet record see c46/CURRENT.md. Run python3 c46/bench.py --unit DIRECTORY.
Use c44/pads.csv, c44/pickup.csv, c38/ranges.csv, c45/screen.csv and c46/operating.csv.
For hot pickup coverage add c46/thermal.csv and run python3 c46/bench.py --thermal DIRECTORY. See c46/HEAT.md.
See c46/SCAN.md for display stress patterns and audio analysis with NumPy and SciPy.
Full regeneration needs the repository.
"""


def package(out, archive):
    from verify_c46_fit import verify

    with tempfile.TemporaryDirectory() as tmp:
        pack = Path(tmp) / "fit.zip"
        verify(pack)
        assemble(out, archive, pack)


def assemble(out, archive, pack):
    files = tracked(
        [
            "c46/",
            "c46*.py",
            "verify_c46.py",
            "verify_c46_fit.py",
            "c12/bench.py",
            "c37/tones.py",
            "c45/service.csv",
            "c45/screen.*",
            "c44/firmware/",
            "c44/bench.py",
            "c44/pads.csv",
            "c44/pickup.csv",
            "c44/relays.svg",
            "c44/input.svg",
            "c44/sources.csv",
            "c44/noise.csv",
            "c38/pickup.py",
            "c38/pickup.csv",
            "c38/ranges.py",
            "c38/ranges.csv",
            "c36/mechanical/guide.svg",
            "c20/mechanical/guide.svg",
            "c33/wires.csv",
            "c21/controller/",
        ]
    )
    check(out)
    assert files["c46/checks.json"] == (out / "checks.json").read_bytes()
    for src in sorted(out.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(out).as_posix()
        files["review/" + rel] = src.read_bytes()
    assert b"C46-M1 INSERT ONLY" in files["c46/power/power.kicad_sch"]
    assert b"C45B S2 POWER" in files["c46/audio/insert.kicad_sch"]
    assert b"C46-M1 + C45B" in files["c46/assembly.html"]
    drawings(files, out, "c46", "c46", cards_from="c44")
    for sheet in ("loss", "thermal"):
        pdf = out / (sheet + ".pdf")
        subprocess.run(["inkscape", BASE / "c46" / (sheet + ".svg"), "-o", pdf], cwd=out, check=True)
        files["review/" + pdf.name] = pdf.read_bytes()
    # Keep a single copy of each model and map. Compare the paired sources
    # against the regenerated fit-only pack before including its STL files.
    with ZipFile(pack) as kit:
        for name in kit.namelist():
            if name.startswith("stl/") or name == "registration.pdf":
                files["c46/mechanical/" + name] = kit.read(name)
            elif name in {
                "fit.json",
                "mounts.csv",
                "reach.csv",
                "print.csv",
                "trial.svg",
                "harness.html",
                "wiring.html",
            }:
                assert kit.read(name) == files["c46/mechanical/" + name]
        assert kit.read("assembly.html") == files["c46/assembly.html"]
    assert sum(k.endswith(".stl") and k.startswith("c46/mechanical/") for k in files) == 26
    for guide in (
        "c46/README.md",
        "c46/CURRENT.md",
        "c46/SCAN.md",
        "c46/HEAT.md",
        "c46/mechanical/README.md",
        "c46/mechanical/display.md",
    ):
        resolve_links(files, guide)
    files["START-HERE.txt"] = START
    checked_zip(archive, files, ("c45/screen.py", "c46/bench.py", "c46/scan.py"), "c45")


def resolve_links(files, guide):
    doc = files[guide].decode()
    for ref in re.findall(r"\]\((?!http|#)([^)]+)\)", doc):
        path = os.path.normpath(os.path.dirname(guide) + "/" + ref)
        name = path.split("#")[0]
        assert not name.startswith("../") and (BASE / name).is_file(), name
        if name not in files:
            doc = doc.replace("](" + ref + ")", "](" + GITHUB + path + ")")
    files[guide] = doc.encode()
