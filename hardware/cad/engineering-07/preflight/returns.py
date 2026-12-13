"""Build an isolated S7R return-via trial from the reviewed S07."""

import argparse
import json
import shutil
import subprocess
from hashlib import sha256
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "signal/signal_main.kicad_pcb"
SITES = {"D_J1005.2": (208.377, 65.5), "A__DAC_RN": (108.643, 75.295)}


def build(work, restore=False):
    if (
        sha256(SOURCE.read_bytes()).hexdigest()
        != json.loads((HERE.parent / "assembly.json").read_text())["boards"]["signal"]
    ):
        raise ValueError("Recheck the proposed vias against this layout")
    shutil.copytree(SOURCE.parent, work, ignore=shutil.ignore_patterns("*.json", "*.kicad_prl", "*.lck"))
    board = work / SOURCE.name
    if restore:
        report = json.loads((HERE / "returns.json").read_text())
        subprocess.run(
            ["patch", "--batch", "--fuzz=0", board.name],
            input=(HERE / "S7R.patch").read_bytes(),
            cwd=work,
            check=True,
        )
        if sha256(board.read_bytes()).hexdigest() != report["trial"]:
            raise ValueError("Wrong restored S7R digest")
        return board
    data = board.read_text()
    for old in ["S07 TRIAL", "SIGNAL   S07"]:
        assert data.count(old) == 1
        data = data.replace(old, old.replace("S07", "S7R"))
    marker = "\t(via\n"
    assert marker in data
    for label, (x, y) in SITES.items():
        uid = uuid5(NAMESPACE_URL, "afx1000/s7r/" + label)
        via = f'''\t(via
\t\t(at {x} {y})
\t\t(size 0.6)
\t\t(drill 0.3)
\t\t(layers "F.Cu" "B.Cu")
\t\t(net "LINK_AGND")
\t\t(uuid "{uid}")
\t)
'''
        data = data.replace(marker, via + marker, 1)
    board.write_text(data)
    for report, opts in [("refill", ["--refill-zones", "--save-board"]), ("reload", [])]:
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "drc",
                *opts,
                "--all-track-errors",
                "--schematic-parity",
                "--severity-all",
                "--format",
                "json",
                "--exit-code-violations",
                "-o",
                report + ".json",
                board.name,
            ],
            cwd=work,
            check=True,
        )
    return board


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Require assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--restore", action="store_true", help="Recreate the reviewed board without KiCad")
    args = parser.parse_args()
    build(args.work.resolve(), restore=args.restore)
