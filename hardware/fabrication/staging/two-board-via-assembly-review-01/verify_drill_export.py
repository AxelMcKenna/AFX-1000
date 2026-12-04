"""Check metric, absolute KiCad through-hole drill exports against the native board."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile

import pcbnew


def native_holes(board):
    holes = []
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            if item.GetViaType() != pcbnew.VIATYPE_THROUGH:
                raise ValueError("Blind or buried vias require a layer-pair drill audit")
            holes.append(("PTH", "ViaDrill", item.GetDrillValue(), item.GetPosition()))
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            bore = pad.GetDrillSize()
            if not (bore.x or bore.y):
                continue
            if bore.x != bore.y:
                raise ValueError(f"Slotted drill at {footprint.GetReference()} requires slot verification")
            plating = "NPTH" if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else "PTH"
            holes.append((plating, "ComponentDrill", bore.x, pad.GetPosition()))
    return holes


def read_export(path, plating):
    tools = {}
    active = None
    function = None
    hits = []
    lines = path.read_text().splitlines()
    if "METRIC" not in lines or "G90" not in lines:
        raise ValueError(f"Expected metric absolute coordinates in {path.name}")
    for line in lines:
        if line.startswith("; #@! TA.AperFunction,"):
            _, _, file_plating, function = line.split(",")
            if file_plating != plating:
                raise ValueError(f"Unexpected plating in {line}")
        elif match := re.fullmatch(r"T(\d+)C([\d.]+)", line):
            if function not in ("ViaDrill", "ComponentDrill"):
                raise ValueError(f"Unknown tool function in {line}")
            tools[match[1]] = (function, round(float(match[2]) * 1e6))
        elif match := re.fullmatch(r"T(\d+)", line):
            active = tools[match[1]]
        elif match := re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line):
            if active is None:
                raise ValueError(f"Missing tool before {line}")
            hits.append((plating, *active, float(match[1]), -float(match[2])))
        elif line not in ("M48", "FMAT,2", "METRIC", "%", "G90", "G05", "T0", "M30", "") and not line.startswith(";"):
            raise ValueError(f"Unsupported drill instruction in {path.name}: {line}")
    return hits


def verify(board_path):
    board = pcbnew.LoadBoard(str(board_path))
    holes = native_holes(board)
    buckets = defaultdict(list)
    counts = Counter()
    for plating, function, diameter, pos in holes:
        x, y = pos.x / 1e6, pos.y / 1e6
        buckets[plating, function, diameter, math.floor(x), math.floor(y)].append((x, y))
        counts[plating, function, diameter] += 1
    maximum = 0.0
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["kicad-cli", "pcb", "export", "drill", "--excellon-separate-th",
                        "--excellon-units", "mm", "--drill-origin", "absolute", "-o", folder,
                        str(board_path)], check=True, capture_output=True)
        for plating in ("PTH", "NPTH"):
            path = Path(folder) / f"{board_path.stem}-{plating}.drl"
            for _, function, diameter, x, y in read_export(path, plating):
                matches = []
                for bx in range(math.floor(x) - 1, math.floor(x) + 2):
                    for by in range(math.floor(y) - 1, math.floor(y) + 2):
                        key = plating, function, diameter, bx, by
                        for pt in buckets.get(key, ()):
                            error = max(abs(pt[0] - x), abs(pt[1] - y))
                            if error <= 0.00050001:
                                matches.append((error, key, pt))
                if len(matches) != 1:
                    raise ValueError(f"{len(matches)} native matches for {plating} {function} at {(x, y)}")
                error, key, pt = matches[0]
                buckets[key].remove(pt)
                maximum = max(maximum, error)
    if any(buckets.values()):
        raise ValueError("The drill export omitted native holes")
    return dict(board=board_path.name, board_sha256=hashlib.sha256(board_path.read_bytes()).hexdigest(),
                kicad=pcbnew.GetBuildVersion(), total=len(holes),
                maximum_axis_rounding_mm=round(maximum, 9),
                tools=[dict(plating=p, function=f, tool_mm=d / 1e6, hits=n)
                       for (p, f, d), n in sorted(counts.items())])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(verify(args.board.resolve()), indent=2) + "\n")
