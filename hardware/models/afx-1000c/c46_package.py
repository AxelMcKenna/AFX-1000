"""Export one C46/C45/C21 set, matching both schematic captions."""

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
W - C45 POWER S2. Use c45/power, c45/power-*.csv and c45/service.csv.
P - C21 controller. Use c21/controller and review/factory-163.
The C45 schematic caption identifies C46-M1 in this export. Wiring drawings cover connectors only.
Never submit the review plots for fabrication. No binary is included.
Start with c46/mechanical/README.md. Print registration.pdf there at actual size.
Use the trial column of print.csv first. The four trial plates are disposable.
Run sha256sum -c SHA256SUMS before editing any sheet.
Run python3 c46/bench.py --test and python3 c45/screen.py --test.
C46 uses c44/pads.csv, c44/pickup.csv and c38/ranges.csv. See c46/README.md for power limits.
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
            "c45/power/",
            "c45/power-*.csv",
            "c45/monitor.svg",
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
            "c37/reservoirs.md",
            "c37/reservoirs.svg",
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
        if rel == "power.kicad_sch":
            key = "c45/power/power.kicad_sch"
            assert (
                files[key]
                .replace(b"C44 INSERT ONLY", b"C46-M1 INSERT ONLY")
                .replace(b"C44 ONLY", b"C46-M1 ONLY")
                == src.read_bytes()
            )
            files[key] = src.read_bytes()
        else:
            files["review/" + rel] = src.read_bytes()
    assert b"C46-M1 INSERT ONLY" in files["c45/power/power.kicad_sch"]
    assert b"C45 S2 POWER" in files["c46/audio/insert.kicad_sch"]
    assert b"C46-M1 + C45" in files["c46/assembly.html"]
    drawings(files, out, "c46", "c45", cards_from="c44")
    subprocess.run(["inkscape", BASE / "c46/loss.svg", "-o", out / "loss.pdf"], cwd=out, check=True)
    files["review/loss.pdf"] = (out / "loss.pdf").read_bytes()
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
    for guide in ("c46/README.md", "c46/mechanical/README.md", "c37/reservoirs.md"):
        resolve_links(files, guide)
    files["START-HERE.txt"] = START
    checked_zip(archive, files, ("c45/screen.py", "c46/bench.py"), "c45")


def resolve_links(files, guide):
    doc = files[guide].decode()
    for ref in re.findall(r"\]\((?!http|#)([^)]+)\)", doc):
        path = os.path.normpath(os.path.dirname(guide) + "/" + ref)
        name = path.split("#")[0]
        assert not name.startswith("../") and (BASE / name).is_file(), name
        if name not in files:
            doc = doc.replace("](" + ref + ")", "](" + GITHUB + path + ")")
    files[guide] = doc.encode()
