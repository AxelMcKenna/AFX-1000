"""Prepare panel coordinates, printed meshes and KiCad faces for the C10 gallery."""

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pcbnew

root = Path(__file__).resolve().parent
dest = Path(sys.argv[1]).resolve()
dest.mkdir(exist_ok=True, parents=True)
os.environ["KICAD9_3DMODEL_DIR"] = str(dest / "empty")


def run(*args):
    subprocess.run(args, check=True)


mech = root / "mechanical"
# Only the key text and the beat labels carry over from C09.
labels = json.loads((root.parent / "c09/mechanical/positions.json").read_text())
pos = {key: labels[key] for key in ("cap_text", "beats")}
for line in (mech / "locations.scad").read_text().splitlines():
    if "=" in line:
        k, v = line.rstrip(";").split("=", 1)
        pos[k] = json.loads(v)
(dest / "positions.json").write_text(json.dumps(pos))
if "--reuse-prints" not in sys.argv:
    with (mech / "print.csv").open() as f:
        names = [row["name"] for row in csv.DictReader(f) if row["name"] != "fit"]
    for name in names:
        run("openscad", "-D", f'part="{name}"', "-o", dest / (name + ".stl"), mech / "chassis.scad")
run("inkscape", mech / "legends.svg", "--export-width=5700", "--export-filename=" + str(dest / "panel.png"))
# Use the face's relieved outline instead of a rectangular board blank.
blank = dest / "board.scad"
blank.write_text(
    f"include <{mech / 'locations.scad'}>\nlinear_extrude(1.6) difference(){{polygon(panel); for(p=mounts) translate(p)circle(d=3.2, $fn=36);}}\n"
)
run("openscad", "-o", dest / "board.stl", blank)
for name, pcb, width, height in [
    ("deck", root / "controller/panel.kicad_pcb", 4800, 2360),
    ("insert", root.parent / "c08/audio/insert.kicad_pcb", 2560, 2560),
]:
    board = pcbnew.LoadBoard(str(pcb))

    def xy(p):
        return [round(p.x / 1e6, 4), round(p.y / 1e6, 4)]

    parts = [
        [
            fp.GetReference(),
            fp.GetValue(),
            str(fp.GetFPID().GetLibItemName()),
            xy(fp.GetPosition()),
            fp.GetOrientationDegrees(),
            [xy(p.GetPosition()) for p in fp.Pads()],
        ]
        for fp in board.GetFootprints()
    ]
    (dest / (name + ".json")).write_text(json.dumps(parts))
    for side in ("top", "bottom") if name == "deck" else ("top",):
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
            str(width),
            "-h",
            str(height),
            "--zoom",
            "1.94" if name == "deck" else "0.92",
            "--output",
            file,
            pcb,
        )
        run("magick", file, "-trim", "+repage", file)
        print(
            name,
            side,
            subprocess.check_output(["magick", "identify", "-format", "%wx%h", file], text=True),
            flush=True,
        )
