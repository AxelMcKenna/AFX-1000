"""Extract a cropped, drilled tile and the actual outer layers of the S07 codec."""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pcbnew as pcb
import shapely as sh

CAD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAD))
from pcb_review_06.prepare import drill_shapes, point, save_mesh  # noqa: E402

BOARD = CAD / "engineering-07/signal/signal_main.kicad_pcb"


def plot(path, side, folder, crop, px_per_mm, name="codec"):
    """Plot at native board coordinates. Render channels are mask openings, ink and copper."""
    svg = folder / f"{name}-{side}.svg"
    subprocess.run(
        [
            "kicad-cli",
            "pcb",
            "export",
            "svg",
            "--mode-single",
            "--page-size-mode",
            "1",
            "--exclude-drawing-sheet",
            "--drill-shape-opt",
            "0",
            "--layers",
            f"{side}.Cu,{side}.Mask,{side}.Silkscreen",
            "-o",
            str(svg),
            str(path),
        ],
        check=True,
    )
    s = svg.read_text()
    inks = {
        "#D864FF": "#FF0000",
        "#02FFEE": "#FF0000",
        "#F2EDA1": "#00FF00",
        "#E8B2A7": "#00FF00",
        "#C83434": "#0000FF",
        "#4D7FC4": "#0000FF",
    }
    used = set(re.findall(r"#[0-9A-F]{6}", s)) - {"#000000"}
    if used - set(inks) or {inks[k] for k in used} != set(inks.values()):
        raise ValueError(f"Expected KiCad default colors, found {used}")
    x, y, x1, y1 = crop.bounds
    w, h = x1 - x, y1 - y
    layers = re.sub(
        r"#[A-F0-9]{6}", lambda m: inks.get(m[0], "#000000"), s[s.index("<g ") : s.index("</svg>")]
    )
    if side == "B":
        layers = f'<g transform="translate({x + x1} 0) scale(-1 1)">{layers}</g>'
    header = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="{x} {y} {w} {h}">'
    )
    svg.write_text(header + layers.replace("opacity:0.4000", "opacity:1.0000") + "</svg>")
    env = {k: v for k, v in os.environ.items() if k not in ("LD_LIBRARY_PATH", "PYTHONPATH")}
    subprocess.run(
        [
            "inkscape",
            str(svg),
            "-w",
            str(round(w * px_per_mm)),
            "--export-background=black",
            "--export-background-opacity=1",
            "-o",
            str(svg.with_suffix(".png")),
        ],
        check=True,
        env=env,
    )


def pad_size(pad):
    # Keep the KiCad box alive while reading its borrowed size vector.
    box = pad.GetBoundingBox()
    return point(box.GetSize())


def extract(path, folder):
    folder.mkdir(exist_ok=True, parents=True)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    board = pcb.LoadBoard(str(path))
    codec = board.FindFootprintByReference("A_U201")
    if not codec or codec.IsFlipped():
        raise ValueError("Expected the trial codec on the front")
    x, y = point(codec.GetPosition())
    tile = sh.box(x - 22, y - 22, x + 22, y + 22)
    if not sh.box(30, 42, 298, 105).contains(tile):
        raise ValueError("Recheck crop after placement change")
    drills = [hole for hole in drill_shapes(board) if hole.intersects(tile)]
    save_mesh("codec", folder, board, tile, drills)
    parts = {}
    for fp in board.GetFootprints():
        if not tile.contains(sh.Point(point(fp.GetPosition()))):
            continue
        pads = {pad.GetNumber(): point(pad.GetPosition()) for pad in fp.Pads() if pad.GetNumber()}
        parts[fp.GetReference()] = dict(
            value=fp.GetValue(),
            side="B" if fp.IsFlipped() else "F",
            center=point(fp.GetPosition()),
            angle=fp.GetOrientationDegrees(),
            pads=pads,
            library_part=str(fp.GetFPID().GetLibItemName()),
        )
    parts["A_U201"]["sizes"] = {pad.GetNumber(): pad_size(pad) for pad in codec.Pads() if pad.GetNumber()}
    assert set(parts["A_U201"]["pads"]) == set(map(str, range(1, 50)))
    for side in "FB":
        plot(path, side, folder, tile, 120)
    if digest != hashlib.sha256(path.read_bytes()).hexdigest():
        raise ValueError("Board changed during export")
    (folder / "codec.json").write_text(json.dumps(dict(sha256=digest, parts=parts), indent=2))


if __name__ == "__main__":
    extract(BOARD, Path(sys.argv[1]).resolve())
