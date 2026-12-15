"""Prepare 1:1 CAD textures and component locations for Blender using KiCad 9."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pcbnew

root = Path(__file__).resolve().parent
dest = Path(sys.argv[1]).resolve()
dest.mkdir(parents=True, exist_ok=True)
# Omit STEP bodies for board-only renders. Blender adds illustrative solids separately.
os.environ["KICAD9_3DMODEL_DIR"] = str(dest / "empty")


def run(*args):
    subprocess.run(args, check=True)


run(
    "inkscape",
    root / "mechanical/legends.svg",
    "--export-width=5000",
    "--export-filename=" + str(dest / "panel.png"),
)
for name, pcb in [
    ("matrix", root / "controller/matrix.kicad_pcb"),
    ("insert", root.parent / "c08/audio/insert.kicad_pcb"),
]:
    board = pcbnew.LoadBoard(str(pcb))
    parts = []

    def xy(p):
        return [round(p.x / 1e6, 4), round(p.y / 1e6, 4)]

    for fp in board.GetFootprints():
        parts.append(
            [
                fp.GetReference(),
                fp.GetValue(),
                str(fp.GetFPID().GetLibItemName()),
                xy(fp.GetPosition()),
                fp.GetOrientationDegrees(),
                [xy(p.GetPosition()) for p in fp.Pads()],
            ]
        )
    (dest / (name + ".json")).write_text(json.dumps(parts))
    for side in ("top", "bottom"):
        file = dest / (name + "-" + side + ".png")
        run(
            "kicad-cli",
            "pcb",
            "render",
            "--side",
            side,
            "--background",
            "transparent",
            "--quality",
            "basic",
            "-w",
            "2560",
            "-h",
            "2560",
            "--zoom",
            "0.92",
            "--output",
            file,
            pcb,
        )
        w, h, dw, dh = map(
            int,
            subprocess.check_output(
                ["magick", "identify", "-format", "%w %h %W %H", file], text=True
            ).split(),
        )
        span = subprocess.check_output(["magick", "identify", "-format", "%@", file], text=True).partition(
            "+"
        )[0]
        (dest / (name + "-" + side + ".scale")).write_text(str(w / int(span.split("x")[0])))
        print(name, side, w, h, span, flush=True)
