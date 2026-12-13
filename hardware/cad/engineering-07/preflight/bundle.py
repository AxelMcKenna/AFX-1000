"""Assemble the unpowered review projects and blank witness kit. No fabrication outputs."""

# ruff: noqa: E402
import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import manifest
import returns

HERE = manifest.HERE
ROOT = HERE.parent
T4 = ROOT / "cooling/t4"
sys.path[:0] = [str(T4), str(ROOT / "qualification")]
import project
import prototype

NOTICE = """AFX-1000   ENGINEERING REVIEW ONLY
Do not order, fabricate, assemble or apply power.

S07 is the current signal layout. S7R is an alternative with two added ground vias.
Both use provisional ESS geometry. Select one signal project for review.
T4 is the separate power trial. Review it with cooling/t4/via-treatment.csv,
the matching kit.step and shell.stl, and the shared sink.step and air.step.
The exposed via on P_C254 requires a solderable filled, planarized and capped finish.
The other two special vias require a continuous rear mask. The two isolated-ground
warnings are open. No purchasing or manufacturing file is authorized.

Read preflight/README.md for results and limits. Reproduction commands and source
links refer to the repository. Use qualification/PROTOTYPE.md and the blank witness
forms only after independent approval. Generated WAVs are offline test stimuli.
"""


def bundle(dest):
    if not __debug__ or manifest.inventory() != json.loads((HERE / "manifest.json").read_text()):
        raise ValueError("Check native data and enable assertions")
    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        returns.build(stage / "S7R", restore=True)
        project.build(stage / "T4", restore=True)
        prototype.stimuli(stage / "qualification/generated")
        files = {"READ-FIRST.txt": NOTICE.encode()}
        for folder, name in [(ROOT / "signal", "S07"), (stage, "")]:
            for p in sorted(folder.rglob("*")):
                if (
                    p.is_file()
                    and not p.name.startswith(("~", "."))
                    and p.suffix not in (".kicad_prl", ".lck", ".bak")
                ):
                    files[(Path(name) / p.relative_to(folder)).as_posix()] = p.read_bytes()
        for name in [
            "qualification/PROTOTYPE.md",
            "qualification/prototype.py",
            "qualification/production.json",
            "bench.py",
            "cooling/cad/sink.step",
            "cooling/cad/air.step",
            "cooling/control/probes.csv",
            "cooling/t4/cad/kit.step",
            "cooling/t4/cad/shell.stl",
            "cooling/t4/cad/layout.json",
            "cooling/t4/inspection.json",
            "cooling/t4/fit-template.csv",
            "cooling/t4/fit.py",
            "cooling/t4/review.pdf",
            "cooling/t4/via-treatment.csv",
            "cooling/windows/audit.json",
        ]:
            files[name] = (ROOT / name).read_bytes()
        for p in sorted(HERE.iterdir()):
            if p.suffix in (".csv", ".json", ".md"):
                files["preflight/" + p.name] = p.read_bytes()
        for name in ["analog", "digital", "data"]:
            cols = "time_ns,clock_V,data_V" if name == "data" else "time_s,feed_A,source_V,load_V"
            files["qualification/" + name + ".csv"] = (cols + "\n").encode()
        files["SHA256SUMS"] = "".join(
            f"{hashlib.sha256(data).hexdigest()}  {path}\n" for path, data in sorted(files.items())
        ).encode()
        with ZipFile(dest, "x", compression=ZIP_DEFLATED) as out:
            for name, content in files.items():
                out.writestr(name, content)


if __name__ == "__main__":
    bundle(Path(sys.argv[1]))
