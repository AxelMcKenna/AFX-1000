"""Pack one matched set, adjusting the unchanged C44 pairing labels for C45."""

import os
import re

from c40_package import BASE, GITHUB, SOURCES, START, checked_zip, drawings, tracked


def package(out, archive):
    files = tracked(
        [s.replace("c40", "c45").replace("c39", "c44") for s in SOURCES]
        + [
            "c44/input.svg",
            "c44/pads.csv",
            "c44/pickup.csv",
            "c44/firmware/",
            "c44/sources.csv",
            "c44/noise.csv",
        ]
    )
    assert files["c45/checks.json"] == (out / "checks.json").read_bytes()
    for src in sorted(out.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(out).as_posix()
        if rel == "insert/insert.kicad_sch":
            key = "c44/audio/insert.kicad_sch"
            assert files[key].replace(b"C40 S2 POWER", b"C45 S2 POWER") == src.read_bytes()
            files[key] = src.read_bytes()
        else:
            files["review/" + rel] = src.read_bytes()
    for key in ("c44/audio/components.json", "c44/audio/bom.csv"):
        assert files[key].count(b"C40 S2") == 1
        files[key] = files[key].replace(b"C40 S2", b"C45 S2")
    for key in ("c45/assembly.html", "c45/non-smt.csv", "c45/orders.csv", "c44/audio/insert.kicad_sch"):
        assert b"C40 S2" not in files[key] and b"C45 S2" in files[key], key
    drawings(files, out, "c44", "c45")
    doc = files["c45/README.md"].decode()
    for ref in re.findall(r"\]\((?!http|#)([^)]+)\)", doc):
        path = os.path.normpath("c45/" + ref)
        name = path.split("#")[0]
        assert not name.startswith("../") and (BASE / name).is_file(), name
        if name not in files:
            doc = doc.replace("](" + ref + ")", "](" + GITHUB + path + ")")
    files["c45/README.md"] = doc.encode()
    files["START-HERE.txt"] = (
        START.replace(b"C40", b"C45")
        .replace(b"c40", b"c45")
        .replace(b"C39", b"C44")
        .replace(b"c39", b"c44")
        .replace(
            b"c38 supplies the winding and range templates for c44/bench.py.",
            b"Use c44/pads.csv, c44/pickup.csv and c38/ranges.csv. PROFILE=c44 only. No firmware binary.",
        )
    )
    checked_zip(archive, files, ("c45/screen.py", "c44/bench.py"), "c45")
