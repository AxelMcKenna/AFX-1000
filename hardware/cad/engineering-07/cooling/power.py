"""Build an isolated P06 cooling trial. Keep all component positions and existing vias."""

import json
import re
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
POWER = HERE.parents[1] / "p06_contact_trial/power"
PCB = "power_protection.kicad_pcb"
EXPECTED = "27c41bf41ca7805a6a9d06576ea75cb6fc31290e47a7f7a0e312a747977e23a3"
RETURNS = ["9215e6e1-1b3b-577e-a5d0-c8d2b6fd05a1", "e26b32ae-ef23-59cd-8213-63337910ef3f"]
WIDTH = 0.70
NECKS = ["e9a84e44-ccde-49a7-9519-aa8dad6200e5", "78242962-dd2c-4520-aab9-015d0aa18095"]
JOINS = [(178.72, 135.18), (176.28, 135.18)]


def build(out):
    assert sha256((POWER / PCB).read_bytes()).hexdigest() == EXPECTED
    shutil.copytree(POWER, out, ignore=shutil.ignore_patterns("*.json", "*.kicad_prl"))
    board = out / PCB
    text = board.read_text()
    for key, neck, (x, y) in zip(RETURNS, NECKS, JOINS):
        end = text.index(f'(uuid "{key}")') + len(f'(uuid "{key}")')
        start = text.rindex("\t(segment", 0, end)
        segment = text[start:end]
        assert "(width 0.4)" in segment and '(net "PWR_AGND")' in segment
        wide = re.sub(r"\(end [^)]+\)", f"(end {x} {y})", segment).replace("width 0.4", f"width {WIDTH}")
        short = re.sub(r"\(start [^)]+\)", f"(start {x} {y})", segment).replace(key, neck)
        text = text[:start] + wide + "\n\t)\n" + short + text[end:]
    board.write_text(text)
    for name, extra in [("refill", ["--refill-zones", "--save-board"]), ("reload", [])]:
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "drc",
                *extra,
                "--severity-all",
                "--schematic-parity",
                "--all-track-errors",
                "--format",
                "json",
                "-o",
                name + ".json",
                PCB,
            ],
            cwd=out,
            check=True,
        )
        check = json.loads((out / (name + ".json")).read_text())
        for field in ["violations", "unconnected_items", "ignored_checks", "schematic_parity"]:
            assert not check[field], check[field][:3]
    print(sha256(board.read_bytes()).hexdigest())


if __name__ == "__main__":
    build(Path(sys.argv[1]))
