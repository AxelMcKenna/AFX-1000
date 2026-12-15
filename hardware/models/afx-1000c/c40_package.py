"""Build a checked review archive from a fresh verify_c40 run."""

import io
import os
import re
import subprocess
import sys
import tempfile
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

BASE = Path(__file__).resolve().parent
SOURCES = [
    "c40/",
    "c40*.py",
    "verify_c40.py",
    "c39/audio/",
    "c39/bench.py",
    "c39/relays.svg",
    "c39/insert-*.csv",
    "c38/pickup.csv",
    "c38/pickup.py",
    "c38/ranges.csv",
    "c38/ranges.py",
    "c21/controller/",
    "c37/wiring.html",
    "c37/harness.html",
    "c33/wires.csv",
]
GITHUB = "https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/"
START = b"""AFX-1000C engineering review only. HOLD orders, fabrication, flashing and powered use.

Open c40/README.md and c40/assembly.html. Use only C40 POWER S2 with C39 and C21 in this set.
W - c40/power, c40/power-bom.csv, c40/power-positions.csv, c40/service.csv
A - c39/audio, c39/insert-bom.csv, c39/insert-positions.csv
P - c21/controller, review/factory-163
The insert schematic caption and K1 notes identify the C40 power pairing in this export.
Manual operations on W and A are combined in c40/non-smt.csv.
Use c40/orders.csv for one unit. Wiring diagrams in c37 cover the unchanged connectors only.
Review plot ZIPs and PDFs are in review, review/insert and review/factory-163.
Do not submit this review set to a fabricator.
Offline tests from archive root use Python 3
  python3 c40/screen.py --test
  python3 c39/bench.py --test
c38 supplies the winding and range templates for c39/bench.py.
Full design regeneration and prior studies require the repository.
"""


def tracked(sources):
    # Include tracked sources only, never local records, caches or backup files.
    paths = subprocess.check_output(["git", "ls-files", "-z", "--", *sources], cwd=BASE).decode().split("\0")
    return {s: (BASE / s).read_bytes() for s in paths if s}


def collect(out):
    files = tracked(SOURCES)
    assert files["c40/checks.json"] == (out / "checks.json").read_bytes()
    for src in sorted(out.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(out).as_posix()
        if rel == "insert/insert.kicad_sch":
            key = "c39/audio/insert.kicad_sch"
            assert files[key].replace(b"C37D S2 POWER", b"C40 S2 POWER") == src.read_bytes()
            files[key] = src.read_bytes()
        else:
            files["review/" + rel] = src.read_bytes()
    for key in ["c39/audio/components.json", "c39/audio/bom.csv"]:
        assert files[key].count(b"C37D S2") == 1
        files[key] = files[key].replace(b"C37D S2", b"C40 S2")
    for key in ["c40/assembly.html", "c40/non-smt.csv", "c40/orders.csv", "c39/audio/insert.kicad_sch"]:
        assert b"C37D S2" not in files[key], key
    drawings(files, out, "c39")
    readme = files["c40/README.md"].decode()
    for ref in re.findall(r"\]\((?!http|#)([^)]+)\)", readme):
        path = os.path.normpath("c40/" + ref)
        local = path.split("#")[0]
        if local not in files:
            assert local in {"c37/TEST.md", "c38/README.md", "c39/README.md"} and (BASE / local).is_file(), (
                local
            )
            readme = readme.replace("](" + ref + ")", "](" + GITHUB + path + ")")
    files["c40/README.md"] = readme.encode()
    files["START-HERE.txt"] = START
    return files


def drawings(files, out, insert, power="c40", *, cards_from=None, controller="c21/controller"):
    for folder, board, plot, entries in [
        (controller, "panel", "factory-163/", 11),
        (insert + "/audio", "insert", "insert/", 12),
        (power + "/power", "power", "", 11),
    ]:
        for ext in ("pcb", "sch", "pro"):
            assert files[f"{folder}/{board}.kicad_{ext}"]
        with ZipFile(io.BytesIO(files[f"review/{plot}{board}-plots-REVIEW.zip"])) as z:
            assert z.testzip() is None and len(z.namelist()) == entries
    for ext in (".kicad_pcb", ".kicad_sch", "-plots-REVIEW.zip"):
        assert sum(k.endswith(ext) for k in files) == 3
    origin = cards_from or insert
    cards = [power + "/monitor.svg", origin + "/relays.svg"]
    for stem in ("probes", "input"):
        if origin + "/" + stem + ".svg" in files:
            cards.append(origin + "/" + stem + ".svg")
    for name in cards:
        target = out / (Path(name).stem + ".pdf")
        subprocess.run(["inkscape", BASE / name, "-o", target], cwd=out, check=True)
        files["review/" + target.name] = target.read_bytes()


def package(out, archive):
    checked_zip(archive, collect(out), ("c40/screen.py", "c39/bench.py"))


def checked_zip(archive, files, tests, power="c40"):
    listing = "".join(f"{sha256(data).hexdigest()}  {k}\n" for k, data in sorted(files.items()))
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        candidate = root / "set.zip"
        with ZipFile(candidate, "w", ZIP_DEFLATED) as z:
            for key, data in sorted(files.items()):
                z.writestr(key, data)
            z.writestr("SHA256SUMS", listing)
        with ZipFile(candidate) as z:
            assert z.testzip() is None
            z.extractall(root)
        subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=root, check=True)
        for test in tests:
            subprocess.run([sys.executable, "-I", test, "--test"], cwd=root, check=True)
        failure = subprocess.run(
            [sys.executable, "-I", power + "/screen.py", "--measurements", power + "/screen.csv"],
            cwd=root,
            capture_output=True,
            text=True,
        )
        assert failure.returncode == 2 and "incomplete" in failure.stderr
        with archive.open("xb") as f:
            f.write(candidate.read_bytes())
