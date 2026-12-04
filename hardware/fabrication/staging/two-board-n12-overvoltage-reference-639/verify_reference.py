"""Check the physical connection added to the negative-rail divider.

Run from the repository root with KiCad's pcbnew available, for example

    PYTHONPATH=. python hardware/fabrication/staging/two-board-n12-overvoltage-reference-639/verify_reference.py
"""

import argparse
from pathlib import Path

from hardware.fabrication.verify_power_pad_joins import verify as verify_joins


def verify(parent, board, refill=True):
    return verify_joins(parent, board, [("N_U15:11", "N_R46:2")], refill=refill)


if __name__ == "__main__":
    project = Path(__file__).resolve().parent
    filename = "power_protection.kicad_pcb"
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--parent", type=Path, default=project.parent / "two-board-n12-output-capacitor-638" / filename)
    cli.add_argument("--board", type=Path, default=project / filename)
    args = cli.parse_args()
    report = verify(args.parent, args.board)
    old, new = report["baseline_opens"], report["native_opens"]
    print(f"Verified {old} → {new} open connections and reproduced the saved zone fills")
