"""Local checks for apparent body overlaps, rear openings and proposed thermal contacts."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import pcbnew as pcb
import shapely as sh
from fit import screen, triangles

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[1]
sys.path.insert(0, str(CAD / "power_completion"))
from check_feed_corridors import polygons, xy  # noqa: E402

sys.path.insert(0, str(CAD))
from pcb_review_06.fit import rectangle  # noqa: E402


def body(fp):
    drawings = [
        s
        for s in fp.GraphicalItems()
        if isinstance(s, pcb.PCB_SHAPE) and s.GetLayer() in (pcb.B_Fab, pcb.F_Fab)
    ]
    (shape,) = drawings
    if shape.GetShapeStr() == "Rect":
        return sh.box(*xy(shape.GetStart()), *xy(shape.GetEnd()))
    assert shape.GetShapeStr() == "Polygon"
    return sh.union_all(list(polygons(shape.GetPolyShape())))


def receiving(board, mesh):
    # Project the legacy inlet allocations onto P06 using today's seat and footprint origins.
    jack, switch = [board.FindFootprintByReference(r) for r in ("I_J1", "I_S1")]
    assert xy(jack.GetPosition()) == (288, 12.1) and xy(switch.GetPosition()) == (302, 2.6)
    assert all(f.GetOrientationDegrees() == 180 and not f.IsFlipped() for f in [jack, switch])
    seat = 7.9 + board.GetDesignSettings().GetBoardThickness() / 1e6
    cases = {
        "jack": ([283.1, -1.9, seat], [292.9, 13.2, seat + 12.31]),
        "switch_body": ([297.2, 0.55, seat], [306.8, 4.65, seat + 4.31]),
        "switch_travel": ([298.75, -1.7, seat], [305.25, 0.55, seat + 4.31]),
    }
    result = {}
    for ref, (low, high) in cases.items():
        offsets = [0, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.0]
        hits = [e for e in offsets if screen(mesh, np.array([low]) - e, np.array([high]) + e)]
        result[ref] = dict(bounds_mm=[low, high], first_surface_hit_expansion_mm=min(hits, default=None))
    return result


def thermal(board):
    vias = [t for t in board.GetTracks() if isinstance(t, pcb.PCB_VIA)]
    coords = np.array([xy(t.GetPosition()) for t in vias])
    radii = np.array([t.GetDrillValue() / 2e6 for t in vias])
    prior = json.loads((CAD / "engineering-06/power/contact-options.json").read_text())
    trial = json.loads((CAD / "p06_contact_trial/power/audit.json").read_text())
    assert prior["board_sha256"] == trial["source_sha256"]
    result = {}
    for ref, item in json.loads((HERE / "fit.json").read_text())["thermal"].items():
        a, b, c, d = item["bounds_mm"]
        gap = item["sampled_shell_gaps_mm"]
        assert len(set(gap)) == 1 and gap[0] > 0
        area = (c - a) * (d - b)
        delta = np.maximum(np.maximum([a - 0.15, b - 0.15] - coords, coords - [c + 0.15, d + 0.15]), 0)
        dist = np.linalg.norm(delta, axis=1) - radii
        # The contact trial verified each old patch remains inside the new obstacle-free region.
        row = trial["contacts"][ref]
        patch = sh.geometry.shape(row.get("polygon", prior["options"][ref]["polygon"]))
        left, bottom, right, top = patch.bounds
        possible = (
            (coords[:, 0] > left - 1)
            & (coords[:, 0] < right + 1)
            & (coords[:, 1] > bottom - 1)
            & (coords[:, 1] < top + 1)
        )
        holes = sh.buffer(sh.points(coords[possible]), radii[possible] + 0.302, quad_segs=20)
        free = patch.difference(sh.union_all(holes))
        alternative = rectangle(free, 0.15, row["center_mm"]) if not free.is_empty else None
        if alternative:
            x, y, u, v = alternative["bounds_mm"]
            sweep = sh.box(x - 0.15, y - 0.15, u + 0.15, v + 0.15)
            assert patch.buffer(1e-6).covers(sweep)
            separation = sh.distance(sweep, sh.points(coords)) - radii
            assert min(separation) >= 0.30 - 1e-7
            alternative["bore_clearance_mm"] = round(float(min(separation)), 5)
        result[ref] = dict(
            bore_clear_option=alternative,
            area_mm2=round(area, 4),
            min_swept_drill_gap_mm=round(float(min(dist)), 5),
            bores_in_sweep=int((dist <= 0).sum()),
            nearest_via_mm=coords[dist.argmin()].tolist(),
            direct_bridge_K_W_at_3_W_mK=round(1000 * gap[0] / (3 * area), 2),
        )
    return result


def run(folder):
    data = json.loads((HERE.parent / "assembly.json").read_text())
    path = CAD / "p06_contact_trial/power/power_protection.kicad_pcb"
    assert sha256(path.read_bytes()).hexdigest() == data["boards"]["power"]
    board = pcb.LoadBoard(str(path))
    gaps = {}
    for r, s, *_ in data["intersections"]:
        left, right = [body(board.FindFootprintByReference(k)) for k in (r, s)]
        gaps[r + "/" + s] = round(left.distance(right), 5)
    return dict(
        sha256=data["boards"]["power"],
        fab_outline_gaps_mm=gaps,
        rear_panel=receiving(board, triangles(folder / "base_rear_panel.stl")),
        thermal=thermal(board),
    )


if __name__ == "__main__":
    (HERE / "receiving.json").write_text(json.dumps(run(Path(sys.argv[1])), indent=2) + "\n")
