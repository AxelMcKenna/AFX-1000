"""Compare the N12 source connector path on two filled KiCad boards."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy

import pcbnew


def measure(path, verifier, pitches):
    board = pcbnew.LoadBoard(str(path.resolve()))
    source, sink = ("N_J4", "1"), ("P_J2", "5")
    geometry = verifier["board_geometry"](board, "PWR_N12_SOURCE", source, sink)
    rows = []
    for pitch in pitches:
        rows.extend(verifier["measure_mesh"](*geometry, source, sink, pitch))
    return {
        "board_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "xy_bounds_mm": geometry[0],
        "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pitch", nargs="+", type=float, default=[0.12, 0.08])
    parser.add_argument(
        "--verifier", type=Path,
        default=Path(__file__).resolve().parent.parent / "two-board-bipolar-star-resistance-01/verify_star.py",
    )
    args = parser.parse_args()
    verifier = runpy.run_path(str(args.verifier))
    report = {
        "kicad": pcbnew.GetBuildVersion(),
        "net": "PWR_N12_SOURCE",
        "source": "N_J4:1",
        "sink": "P_J2:5",
        "model": verifier["MODEL"],
        "parent": measure(args.parent, verifier, args.pitch),
        "candidate": measure(args.candidate, verifier, args.pitch),
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n")
