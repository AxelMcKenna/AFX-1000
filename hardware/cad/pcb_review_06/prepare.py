"""Build a bare-board mesh and material channels from the hash-checked KiCad exports."""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pcbnew as pcb
import shapely as sh

SOURCE = Path(__file__).resolve().parents[1] / "engineering-06"
HASHES = json.loads((SOURCE / "manifest.json").read_text())


def checked(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[str(path.relative_to(SOURCE))]:
        raise ValueError(f"Source changed, refresh the design review first: {path}")
    return path


def texture(board, face, folder, width):
    # R = mask openings, G = ink, B = outer copper. Copper is always
    # plotted from above. KiCad's B.SilkS + B.Mask file is already mirrored.
    copper = checked(next(board.glob(f"plots/*-{face}_Cu.svg"))).read_text()
    faceplot = checked(board / f"{face}.svg").read_text()
    size = re.search(r'viewBox="0.0000 0.0000 ([\d.]+) ([\d.]+)"', copper)
    head = copper[: copper.index("<title>")]
    colors = {
        "#D864FF": "#FF0000",
        "#02FFEE": "#FF0000",
        "#F2EDA1": "#00FF00",
        "#E8B2A7": "#00FF00",
        "#C83434": "#0000FF",
        "#4D7FC4": "#0000FF",
    }

    def layers(src):
        body = src[src.index("<g ") : src.index("</svg>")]
        body = re.sub(r"#[A-F0-9]{6}", lambda m: colors.get(m[0], "#000000"), body)
        return body.replace("opacity:0.4000", "opacity:1.0000")

    copper = layers(copper)
    if face == "B":
        copper = f'<g transform="translate({size[1]} 0) scale(-1 1)">{copper}</g>'
    svg = folder / f"{board.name}-{face}.svg"
    svg.write_text(head + copper + layers(faceplot) + "</svg>")
    env = {k: v for k, v in os.environ.items() if k not in ("LD_LIBRARY_PATH", "PYTHONPATH")}
    subprocess.run(
        [
            "inkscape",
            str(svg),
            "-w",
            str(width),
            "--export-background=black",
            "--export-background-opacity=1",
            "-o",
            str(svg.with_suffix(".png")),
        ],
        check=True,
        env=env,
    )


def point(v):
    return (v.x / 1e6, v.y / 1e6)


def mesh(name, out):
    data = json.loads(checked(SOURCE / "pair.json").read_text())[name]
    profile = sh.Polygon(data["profile_mm"])
    pcbfile = checked(SOURCE / name / data["file"])
    board = pcb.LoadBoard(str(pcbfile))
    drills = drill_shapes(board)
    report = json.loads(checked(SOURCE / name / "drill-export.json").read_text())
    assert len(drills) == report["total"] and data["sha256"] == report["board_sha256"]
    save_mesh(name, out, board, profile, drills)


def drill_shapes(board):
    drills = []
    for t in board.GetTracks():
        if isinstance(t, pcb.PCB_VIA):
            drills.append(sh.Point(point(t.GetPosition())).buffer(t.GetDrillValue() / 2e6, quad_segs=4))
    for p in board.GetPads():
        if p.GetDrillSize().x:
            seg = p.GetEffectiveHoleShape()
            drills.append(
                sh.LineString([point(seg.GetStart()), point(seg.GetEnd())]).buffer(
                    seg.GetWidth() / 2e6, quad_segs=12
                )
            )
    return drills


def save_mesh(name, out, board, profile, drills):
    surface = profile.difference(sh.union_all(drills))
    assert surface.geom_type == "Polygon" and surface.is_valid
    # Tile the triangulation to keep dense via fields inexpensive.
    trees = sh.STRtree(drills)
    tris = []
    x0, y0, x1, y1 = profile.bounds
    for x in np.arange(x0, x1, 16):
        for y in np.arange(y0, y1, 16):
            box = sh.box(x, y, x + 16, y + 16)
            g = profile.intersection(box)
            if g.area == 0:
                continue
            cut = g.difference(sh.union_all([drills[i] for i in trees.query(box)]))
            triangles = sh.constrained_delaunay_triangles(cut)
            tris.extend(sh.get_parts(triangles))
    assert abs(sum(t.area for t in tris) - surface.area) < 1e-5
    faces = sh.get_coordinates(sh.orient_polygons(tris)).reshape(-1, 4, 2)[:, :3, :]
    walls = []
    for ring in [surface.exterior, *surface.interiors]:
        p = np.asarray(ring.coords)
        walls.append(np.stack([p[:-1], p[1:]], axis=1))
    np.savez(
        out / f"{name}.npz",
        faces=faces,
        walls=np.concatenate(walls),
        thickness=board.GetDesignSettings().GetBoardThickness() / 1e6,
        bounds=profile.bounds,
    )
    print(name, len(drills), len(tris), profile.bounds, flush=True)


if __name__ == "__main__":
    name, work = sys.argv[1], Path(sys.argv[2]).resolve()
    work.mkdir(exist_ok=True, parents=True)
    if sys.argv[3] == "mesh":
        mesh(name, work)
    else:
        texture(SOURCE / name, sys.argv[3], work, round(24 * (268 if name == "signal" else 320)))
