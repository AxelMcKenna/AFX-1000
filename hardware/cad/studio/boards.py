"""Build both PCB meshes, plotted layers and front component locations for the studio."""

import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path

import pcbnew as pcb
import shapely as sh
from codec_mesh import BOARD, CAD, drill_shapes, pad_size, plot, point, save_mesh
from revisions import board_hashes

sys.path.insert(0, str(CAD / "power_completion"))
from check_feed_corridors import polygons


def population(board):
    parts = {}
    for fp in board.GetFootprints():
        if fp.IsFlipped():
            continue
        pins = []
        for pad in fp.Pads():
            width, height = pad_size(pad)
            if not (0 < width < 100 and 0 < height < 100):
                raise ValueError(f"Invalid pad bounds on {fp.GetReference()}")
            pins.append([*point(pad.GetPosition()), width, height, pad.GetDrillSize().x / 1e6])
        if not pins:
            continue
        court = sh.union_all(list(polygons(fp.GetCourtyard(pcb.F_CrtYd))))
        if court.is_empty:
            court = sh.Point(point(fp.GetPosition())).buffer(1.2)
        parts[fp.GetReference()] = dict(value=fp.GetValue(), pins=pins, case=court.bounds)
    return parts


def prepare(out, *, trials=False):
    out.mkdir(exist_ok=True, parents=True)
    hashes = board_hashes(trials)
    paths = {"signal": BOARD, "power": CAD / "p06_contact_trial/power/power_protection.kicad_pcb"}
    if trials:
        paths = {
            "signal": out / "S7R/signal_main.kicad_pcb",
            "power": out / "T4/power_protection.kicad_pcb",
        }
    for name, path in paths.items():
        if sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Refresh the assembly check for {path}")
        board = pcb.LoadBoard(str(path))
        edges = [e for e in board.GetDrawings() if e.GetLayer() == pcb.Edge_Cuts]
        if any(e.GetShapeStr() != "Line" for e in edges):
            raise ValueError("Review non-linear board outline")
        lines = [sh.LineString([point(e.GetStart()), point(e.GetEnd())]) for e in edges]
        (profile,) = sh.polygonize(lines).geoms
        assert profile.is_valid and profile.boundary.equals(sh.union_all(lines))
        parts = population(board)
        save_mesh(name, out, board, profile, drill_shapes(board))
        for side in "FB":
            plot(path, side, out, profile, 24, name)
        if sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError("Board changed during export")
        (out / f"{name}.json").write_text(json.dumps(dict(sha256=hashes[name], parts=parts)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--trials", action="store_true", help="Use restored S7R and T4 projects in OUT")
    args = parser.parse_args()
    prepare(args.out.resolve(), trials=args.trials)
