"""Create the standalone P06-T4 trial from the frozen T3 source."""

import argparse
import gzip
import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "windows"))
import board  # noqa: E402

SITE = (229.66, 137.65)
ID = str(uuid5(NAMESPACE_URL, "afx1000/t4/c254/1"))


def source():
    original = board.layout()
    assert (
        sha256(original.encode()).hexdigest()
        == json.loads((board.HERE / "audit.json").read_text())["trial_sha256"]
    )
    start = original.index("\t(via\n")
    via = f'''\t(via
\t\t(at {SITE[0]} {SITE[1]})
\t\t(size 0.6)
\t\t(drill 0.3)
\t\t(layers "F.Cu" "B.Cu")
\t\t(net "PWR_V5_REG_SRC")
\t\t(uuid "{ID}")
\t)
'''
    return original[:start] + via + original[start:]


def verify_erc(report):
    def warnings(r):
        return sorted(
            (v["severity"], v["type"], item["uuid"])
            for sheet in r["sheets"]
            for v in sheet["violations"]
            for item in v["items"]
        )

    expected = json.loads((board.BASE / "erc.json").read_text())
    if (
        report["ignored_checks"]
        or warnings(report) != warnings(expected)
        or sum(len(s["violations"]) for s in report["sheets"]) != 2
    ):
        raise ValueError("Unexpected schematic findings. Inspect erc.json")


def build(out, restore=False):
    shutil.copytree(board.BASE, out, ignore=shutil.ignore_patterns("*.json", "*.kicad_prl", "*.lck"))
    if restore:
        path = out / board.PCB
        path.write_text(board.layout())
        subprocess.run(
            ["patch", "--batch", "--fuzz=0", board.PCB],
            input=gzip.decompress((ROOT / "T4.patch.gz").read_bytes()),
            cwd=out,
            check=True,
        )
        if board.digest(path) != json.loads((ROOT / "inspection.json").read_text())["board_sha256"]:
            raise ValueError("Restored board digest mismatch")
        return
    (out / board.PCB).write_text(source())
    for name, opts in [("refill", ["--refill-zones", "--save-board"]), ("saved", [])]:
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
                board.PCB,
            ],
            cwd=out,
            check=True,
        )
        result = json.loads((out / (name + ".json")).read_text())
        for key in ["violations", "unconnected_items", "ignored_checks", "schematic_parity"]:
            assert not result[key], result[key][:3]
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

    verify_erc(json.loads((out / "erc.json").read_text()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--restore",
        action="store_true",
        help="Restore the exact checked file with GNU patch, without running KiCad.",
    )
    args = parser.parse_args()
    build(args.output, args.restore)
