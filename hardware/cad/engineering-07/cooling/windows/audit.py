"""Inspect T3 delivered mask, wettable distances and native copper under tolerances."""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pcbnew as pcb
import shapely as sh
from board import BASE, HERE, PCB, WINDOWS, digest, layout

CAD = HERE.parents[2]
ROOT = CAD.parents[1]
sys.path[:0] = [
    str(ROOT),
    str(CAD / "power_completion"),
    str(ROOT / "hardware/fabrication/staging/two-board-via-assembly-review-01"),
]
from check_feed_corridors import xy  # noqa: E402
from check_supply_planes import fill  # noqa: E402
from measure_openings import openings  # noqa: E402

EDGE = 0.075


def export(project, folder):
    folder.mkdir()
    subprocess.run(
        [
            "kicad-cli",
            "pcb",
            "export",
            "gerbers",
            "--layers",
            "F.Mask,B.Mask,F.Paste,B.Paste,B.Cu",
            "-o",
            str(folder) + "/",
            str(project / PCB),
        ],
        check=True,
    )


def normalized(path):
    return [
        l
        for l in path.read_text().splitlines()
        if not l.startswith(("%TF.CreationDate,", "G04 Created by KiCad"))
    ]


def plots(folder):
    def plot(side, ext):
        return next((folder / side).glob("*." + ext))

    for suffix in ["gbp", "gtp", "gts", "gbl"]:
        assert normalized(plot("before", suffix)) == normalized(plot("after", suffix)), suffix
    old, new = [openings(plot(side, "gbs")) for side in ("before", "after")]
    paste = openings(plot("after", "gbp"))
    a, b = sh.union_all(old.geometries), sh.union_all(new.geometries)
    added = sh.union_all([sh.box(l, -d, r, -u) for l, u, r, d in WINDOWS.values()])
    assert a.disjoint(added)
    assert b.symmetric_difference(a.union(added)).area < 1e-7
    return a, sh.union_all(paste.geometries)


def check(project, folder):
    assert (project / PCB).read_text() == layout()
    old, paste = plots(folder)
    board = pcb.LoadBoard(str((project / PCB).resolve()))
    agnd = fill(board, "PWR_AGND", pcb.B_Cu)
    vias = [
        (xy(t.GetPosition()), t.GetDrillValue() / 2e6)
        for t in board.GetTracks()
        if isinstance(t, pcb.PCB_VIA)
    ]
    assert len(vias) == 3252
    out = dict(
        source_sha256=digest(BASE / PCB),
        trial_sha256=digest(project / PCB),
        layers_unchanged=["B.Cu", "F.Mask", "F.Paste", "B.Paste"],
        mask_edge_budget_mm=EDGE,
        openings={},
    )
    for name, (l, u, r, d) in WINDOWS.items():
        mask = sh.box(l, u, r, d)
        sweep = sh.box(l - EDGE, u - EDGE, r + EDGE, d + EDGE)
        assert agnd.covers(sweep)
        # Both apertures can grow. Budget a further 75 um on existing mask and paste artwork.
        flip = sh.box(l - EDGE, -d - EDGE, r + EDGE, -u + EDGE)
        web = flip.distance(old) - EDGE
        solder = flip.distance(paste) - EDGE
        dist, p = min((sweep.distance(sh.Point(point)) - rad, point) for point, rad in vias)
        copper = sweep.distance(agnd.boundary)
        assert min(web, solder) > 0.20 and dist > 0.20 and copper > 0.10, (web, solder, dist, copper)
        out["openings"][name] = dict(
            bounds_mm=[l, u, r, d],
            area_mm2=round(mask.area, 4),
            nearest_via_xy_mm=p,
            mask_web_mm=round(web, 5),
            paste_clearance_mm=round(solder, 5),
            nominal_bore_clearance_after_mask_error_mm=round(dist, 5),
            ground_edge_margin_mm=round(copper, 5),
        )
    return out


def main(project):
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        export(BASE, folder / "before")
        export(project, folder / "after")
        result = check(project, folder)
    for report in ("saved", "refill"):
        check_drc = json.loads((project / (report + ".json")).read_text())
        for field in ("violations", "unconnected_items", "ignored_checks", "schematic_parity"):
            assert not check_drc[field]
    (HERE / "audit.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
