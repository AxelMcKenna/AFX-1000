"""P06 nominal body clearances and rectangular rear insulator candidates."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import shapely as sh

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "engineering-06"
P = BASE / "power"
STEP = 0.1
MIN = 15


def read(path):
    return json.loads(path.read_text())


def rectangle(patch, offset, center, require_center=False):
    """Largest axis-aligned full-cell rectangle. Prefer center coverage on ties."""
    x0, y0, x1, y1 = patch.bounds
    xs = x0 + np.arange(round((x1 - x0) / STEP)) * STEP
    ys = y0 + np.arange(round((y1 - y0) / STEP)) * STEP
    # A square expansion contains any radial offset <= the same distance.
    cells = sh.box(xs - offset, ys[:, None] - offset, xs + STEP + offset, ys[:, None] + STEP + offset)
    sh.prepare(patch)
    grid = sh.covers(patch, sh.set_precision(cells, 0.00001))
    hist = [0] * (len(xs) + 1)
    best = None
    for j, row in enumerate(grid):
        stack = []
        for i in range(len(hist)):
            hist[i] = hist[i] + 1 if i < len(xs) and row[i] else 0
            start = i
            while stack and stack[-1][1] > hist[i]:
                start, h = stack.pop()
                if h < MIN or i - start < MIN:
                    continue
                bounds = [xs[start], ys[j - h + 1], xs[i - 1] + STEP, ys[j] + STEP]
                a, b, c, d = bounds
                x, y = center
                centered = (
                    a + offset - 1e-8 <= x <= c - offset + 1e-8
                    and b + offset - 1e-8 <= y <= d - offset + 1e-8
                )
                if require_center and not centered:
                    continue
                score = (
                    (i - start) * h,
                    centered,
                    min(i - start, h),
                    -((a + c - 2 * x) ** 2 + (b + d - 2 * y) ** 2),
                )
                if best is None or score > best[0]:
                    best = (score, bounds)
            if not stack or stack[-1][1] < hist[i]:
                stack.append((start, hist[i]))
    if best is None:
        return None
    a, b, c, d = [round(float(x), 5) for x in best[1]]
    guard = sh.set_precision(sh.box(a - offset, b - offset, c + offset, d + offset), 0.00001)
    if not patch.covers(guard):
        raise ValueError((guard.bounds, offset, guard.difference(patch).area))
    return dict(
        bounds_mm=[a, b, c, d],
        size_mm=[round(c - a, 3), round(d - b, 3)],
        area_mm2=round((c - a) * (d - b), 3),
        center_covered_at_all_offsets=bool(best[0][1]),
    )


def run():
    import pcbnew as pcb

    sys.path.insert(0, str(HERE.parent))
    from check_pair_outline import shape

    source = P / "power_protection.kicad_pcb"
    board = pcb.LoadBoard(str(source))
    digest = sha256(source.read_bytes()).hexdigest()
    contact = read(P / "contact-options.json")
    thermal = read(P / "thermal-regions.json")
    boxes = read(P / "envelopes.json")
    assert contact["board_sha256"] == thermal["board_sha256"] == digest
    assert contact["freshness_key"] == boxes["freshness_key"]
    assert read(BASE / "pair.json")["power"]["sha256"] == digest
    details = {}

    def part(ref):
        if ref not in details:
            f = board.FindFootprintByReference(ref)
            assert f.GetLayer() == pcb.B_Cu
            (fab,) = [
                i for i in f.GraphicalItems() if i.GetLayer() == pcb.B_Fab and isinstance(i, pcb.PCB_SHAPE)
            ]
            assert fab.GetShape() in (pcb.SHAPE_T_POLY, pcb.SHAPE_T_RECT)
            pts = fab.GetPolyPoints() if fab.GetShape() == pcb.SHAPE_T_POLY else fab.GetRectCorners()
            body = sh.Polygon([(x / 1e6, y / 1e6) for x, y in pts])
            court = shape(f.GetCourtyard(pcb.B_CrtYd))
            assert court.covers(body)
            details[ref] = (body, court)
        return details[ref]

    conflicts = []
    for record in boxes["courtyard_check"]:
        a, b = record["references"]
        x, cx = part(a)
        y, cy = part(b)
        assert abs(cx.distance(cy) - record["courtyard_gap_mm"]) < 0.00001
        conflicts.append(
            dict(
                parts=[a, b],
                nominal_body_gap_mm=round(x.distance(y), 5),
                courtyard_gap_mm=record["courtyard_gap_mm"],
                inherited_overlap_mm2=record["box_overlap_mm2"],
            )
        )
    trials = {}
    for ref, option in contact["options"].items():
        patch = sh.set_precision(sh.geometry.shape(option["polygon"]), 0.00001)
        center = thermal["projected_regions"][ref]["candidate_pose_mm_deg"][:2]
        assert abs(patch.area - option["patch_mm2"]) < 0.0001
        assert option["clearance_mm"] >= 0.3
        trials[ref] = dict(
            center_mm=center,
            base_area_mm2=option["patch_mm2"],
            base_clearance_mm=option["clearance_mm"],
            centered_015=rectangle(patch, 0.15, center, require_center=True),
            cases={f"{offset:.2f}": rectangle(patch, offset, center) for offset in [0, 0.10, 0.15, 0.25]},
        )
    return dict(
        power_sha256=digest,
        grid_mm=STEP,
        minimum_side_mm=STEP * MIN,
        gaps=conflicts,
        bodies={r: sh.geometry.mapping(v[0]) for r, v in details.items()},
        contacts=trials,
        installed_fit_verified=False,
        thermal_performance_verified=False,
    )


if __name__ == "__main__":
    (HERE / "fit.json").write_text(json.dumps(run(), indent=2) + "\n")
