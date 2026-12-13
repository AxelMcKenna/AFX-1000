"""Steady-state sensitivity screen. All temperatures are scenarios, never measurements."""

import json

import numpy as np
from design import (
    ACCESS_R,
    BOND,
    CERAMIC,
    FIN_H,
    FIN_W,
    GEL,
    HERE,
    PLATE,
    TAP_R,
    THICK,
    centered,
    read,
    sections,
)
from post import post_resistance
from scipy import sparse
from scipy.sparse.linalg import spsolve

K_AL = 167
AMBIENT = 40
WHOLE = 35.4315


def resistance(area, gap=GEL, k_gel=6, k_ceramic=150, k_bond=3):
    # Each term is a series slab. No package, board or contact resistances in this value.
    return 1000 * (gap / k_gel + CERAMIC / k_ceramic + BOND / k_bond) / area


def solve(d, h, dx=1, profile_fn=sections, base_offset=centered):
    x0, y0, x1, y1 = PLATE
    x, y = np.meshgrid(np.arange(x0 + dx / 2, x1, dx), np.arange(y0 + dx / 2, y1, dx))
    active = np.ones(x.shape, bool)
    for pts, radius in [(d["access"], ACCESS_R), (d["clamps"] + d["feet"], TAP_R)]:
        for a, b in pts:
            active &= (x - a) ** 2 + (y - b) ** 2 > radius**2

    # Integrate exact rectangular heat footprints on the grid, including subcell lands.
    def span(axis, lo, hi):
        return np.maximum(0, np.minimum(axis + dx / 2, hi) - np.maximum(axis - dx / 2, lo))

    q = np.zeros_like(x)
    indices = []
    for key, c in d["contacts"].items():
        a, b = c["center"]
        ox, oy = base_offset(key)
        a, b = a + ox, b + oy
        w, l, _ = profile_fn(key, c["size"])[0]
        area = span(x, a - w / 2, a + w / 2) * span(y, b - l / 2, b + l / 2)
        assert abs(area[active].sum() - w * l) < 1e-7, key
        q += area * c["watts"] / (w * l)
        indices.append((key, area > 0))
    # Only outer face and two long rib sides. Tip replaces its projected footprint.
    # No shell convection, radiation, edge cooling or in-plane conduction via ribs.
    area = np.full_like(x, dx**2)
    for a, b in d["feet"]:
        area[(x - a) ** 2 + (y - b) ** 2 <= 9**2] = 0
    mL = FIN_H * 0.001 * np.sqrt(2 * h / (K_AL * FIN_W * 0.001))
    eta = np.tanh(mL) / mL
    for a, b, c in d["ribs"]:
        col = np.argmin(abs(x[0] - a))
        area[:, col] += 2 * eta * FIN_H * span(y[:, 0], b, c)
    film = area[active] * 1e-6 * h
    ids = np.full(x.shape, -1)
    ids[active] = np.arange(active.sum())
    pairs = []
    for axis in (0, 1):
        a = np.swapaxes(ids, 0, axis)
        pairs.append(np.array([a[1:].ravel(), a[:-1].ravel()]))
    edges = np.hstack(pairs)
    i, j = edges[:, (edges >= 0).all(0)]
    links = sparse.coo_matrix((np.ones(len(i)), (i, j)), shape=(len(film),) * 2).tocsr()
    links += links.T
    laplacian = sparse.diags(np.asarray(links.sum(axis=1)).ravel()) - links
    rise = spsolve(laplacian * (K_AL * THICK * 0.001) + sparse.diags(film), q[active])
    rejected = rise @ film
    assert abs(rejected - q.sum()) < 1e-6
    grid = np.full_like(x, np.nan)
    grid[active] = AMBIENT + rise
    peaks = {key: float(grid[inside].max()) for key, inside in indices}
    return dict(
        h=h,
        cell_mm=dx,
        peak_base_C=round(float(np.nanmax(grid)), 3),
        rejected_W=round(float(rejected), 7),
        effective_area_m2=round(float(film.sum() / h), 5),
        land_C=peaks,
    ), grid


def report(d):
    cases = []
    for h in [2, 3, 5, 8]:
        case, grid = solve(d, h)
        case["land_C"] = {k: round(v, 3) for k, v in case["land_C"].items()}
        cases.append(case)
    nominal = cases[2]
    fine, _ = solve(d, 5, 0.5)
    error = max(abs(fine["land_C"][k] - v) for k, v in nominal["land_C"].items())
    assert error < 0.5
    paths = {}
    for name, c in d["contacts"].items():
        area = np.prod(c["size"])
        r = resistance(area)
        straight = r
        poor = resistance(area, 0.23, 4, 130, 2)
        if len(sections(name, c["size"])) > 1:
            r = post_resistance(name, c["size"], GEL, 6, 150, 3)
            poor = post_resistance(name, c["size"], 0.23, 4, 130, 2)
            assert r < straight

        # Illustrative additional drop across a film covering the exact tip.
        # The copper-side rise depends on the actual area, mask and parallel paths.
        film_drop = c["watts"] * 1000 * 0.020 / (0.20 * area)
        paths[name] = dict(
            extra_drop_20um_mask_at_0p2_W_mK=round(film_drop, 2),
            area_mm2=round(float(area), 3),
            ideal_filler_only_K_W=round(5100 / (3 * area), 2),
            straight_K_W=round(straight, 2),
            stack_K_W=round(r, 2),
            stack_rise_C=round(c["watts"] * r, 2),
            hot_face_at_h5_C=round(nominal["land_C"][name] + c["watts"] * r, 2),
            adverse_hot_face_at_h3_C=round(cases[1]["land_C"][name] + c["watts"] * poor, 2),
        )
    q = sum(c["watts"] for c in d["contacts"].values())

    def flow(w):
        # Delivered cubic feet per minute for a 10 K bulk rise at 40 C.
        return round(w / (1.127 * 1007 * 10 * 0.00047194745), 2)

    return dict(
        status="Conditional model only. No hardware acceptance.",
        ambient_C=AMBIENT,
        historical_whole_W=WHOLE,
        landed_W=round(q, 8),
        other_supply_W=round(sum(d["unlanded_W"].values()), 8),
        air_CFM_10K_full=flow(WHOLE),
        air_CFM_10K_all_lands_exported=flow(WHOLE - q),
        mesh_delta_C=round(error, 4),
        cases=cases,
        contacts=paths,
    )


if __name__ == "__main__":
    result = report(read(HERE / "layout.json"))
    (HERE / "thermal.json").write_text(json.dumps(result, indent=2) + "\n")
    print([(r["h"], r["peak_base_C"], r["effective_area_m2"]) for r in result["cases"]])
    print([(k, v["hot_face_at_h5_C"], v["adverse_hot_face_at_h3_C"]) for k, v in result["contacts"].items()])
