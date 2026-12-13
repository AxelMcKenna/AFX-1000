"""Regenerate the isolated trial from the exact P06 revision into a new directory."""

import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
POWER = HERE.parent / "engineering-06/power"
PCB = "power_protection.kicad_pcb"
SOURCE_HASH = "a9068240f63a92335349f93136b631e40d3cd954f349f4a5398fcde92b492807"


def reroute(text):
    edits = [
        ("(at 196.1 121.28)", "(at 196.1 120.98)"),
        ("(at 230 145.6)", "(at 230 145.92)"),
        ("(at 228.525 149.1 90)", "(at 228.525 149.33 90)"),
        ("(start 197.575 122.25)", "(start 197.575 121)"),
    ]
    for old, new in edits:
        if text.count(old) != 1:
            raise ValueError(old)
        text = text.replace(old, new)
    marker = '\t\t(uuid "b76fb086-2776-50c3-a8c7-07421dd82dab")\n\t)\n'
    if text.count(marker) != 1:
        raise ValueError(marker)
    return text.replace(
        marker,
        marker
        + """\t(segment
\t\t(start 194.625 122.425)
\t\t(end 194.625 121)
\t\t(width 0.6)
\t\t(layer "B.Cu")
\t\t(net "PWR_DC_IN")
\t\t(uuid "d129553f-c423-4b64-b160-c2eae9742ba0")
\t)
""",
    )


def build(out):
    if sha256((POWER / PCB).read_bytes()).hexdigest() != SOURCE_HASH:
        raise ValueError("Refresh the trial for the changed power board")
    out.mkdir(parents=True, exist_ok=False)
    for folder in ("libraries", "symbols"):
        shutil.copytree(POWER / folder, out / folder)
    for src in [
        *POWER.glob("*.kicad_sch"),
        POWER / "power_protection.kicad_pro",
        POWER / "power_protection.kicad_dru",
        POWER / "fp-lib-table",
        POWER / "sym-lib-table",
    ]:
        shutil.copy2(src, out / src.name)
    (out / PCB).write_text(reroute((POWER / PCB).read_text()))
    for report, extra in [("drc", ["--refill-zones", "--save-board", "--all-track-errors"]), ("reload", [])]:
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "drc",
                *extra,
                "--severity-all",
                "--schematic-parity",
                "--format",
                "json",
                "-o",
                report + ".json",
                PCB,
            ],
            cwd=out,
            check=True,
        )
        data = json.loads((out / (report + ".json")).read_text())
        for key in ["ignored_checks", "violations", "unconnected_items", "schematic_parity"]:
            if data[key]:
                raise ValueError((report, key, data[key]))
    subprocess.run(
        [
            "kicad-cli",
            "sch",
            "erc",
            "--severity-all",
            "--format",
            "json",
            "-o",
            "erc.json",
            "power_protection.kicad_sch",
        ],
        cwd=out,
        check=True,
    )
    actual = json.loads((out / "erc.json").read_text())
    baseline = json.loads((POWER / "erc.json").read_text())
    if actual["ignored_checks"] or actual["sheets"] != baseline["sheets"]:
        raise ValueError("ERC differs from the P06 baseline")
    with (out / "audit.json").open("w") as f:
        subprocess.run([sys.executable, str(HERE / "audit.py"), str(out)], stdout=f, check=True)


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve())
