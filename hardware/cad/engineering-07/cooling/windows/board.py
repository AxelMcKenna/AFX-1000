"""P06-T3. The only layout edits allowed are two paste-free B.Mask apertures."""

import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "power"
PCB = "power_protection.kicad_pcb"
WINDOWS = {
    "P_U20": (176.65, 131.85, 181.05, 133.35),
    "P_U101": (195.65, 123.25, 197.85, 124.45),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def layout():
    assert digest(BASE / PCB) == json.loads((HERE.parent / "copper.json").read_text())["candidate"]
    source = (BASE / PCB).read_text()
    start = source.index("\t(gr_line\n")
    drawings = ""
    for ref, (a, b, c, d) in WINDOWS.items():
        uid = uuid5(NAMESPACE_URL, "afx1000/t3/thermal-window/" + ref)
        drawings += f'''\t(gr_rect
\t\t(start {a} {b})
\t\t(end {c} {d})
\t\t(stroke (width 0) (type solid))
\t\t(fill yes)
\t\t(layer "B.Mask")
\t\t(uuid "{uid}")
\t)
'''
    return source[:start] + drawings + source[start:]


def build(out):
    shutil.copytree(BASE, out, ignore=shutil.ignore_patterns("*.json", "*.kicad_prl", "*.lck"))
    (out / PCB).write_text(layout())
    # Keep the stored file byte-identical outside the mask additions.
    for name, opts in [("saved", []), ("refill", ["--refill-zones"])]:
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "drc",
                "--schematic-parity",
                "--all-track-errors",
                "--severity-all",
                "--format",
                "json",
                "-o",
                name + ".json",
                *opts,
                PCB,
            ],
            cwd=out,
            check=True,
        )
        report = json.loads((out / (name + ".json")).read_text())
        for field in ["violations", "unconnected_items", "ignored_checks", "schematic_parity"]:
            assert not report[field], report[field][:3]
    assert (out / PCB).read_text() == layout()


if __name__ == "__main__":
    build(Path(sys.argv[1]))
