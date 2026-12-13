"""2-D electrostatic cross-sections and a lossless LINK_BCLK step sensitivity screen."""

import json
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import laplacian
from scipy.sparse.linalg import spsolve

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "engineering-06"))
import clock  # noqa: E402
from clock_load import PERIOD, N, metrics, pulse  # noqa: E402


def capacitance(below, above, er, step=5, span=1200):
    # Half section in micrometres, symmetry boundary at x=0. Unconnected boundaries
    # have zero normal flux. The exposed trace has air above the substrate.
    top = below + 35 + (above or 800)
    assert all(v % step == 0 for v in [below, 35, top, 100, span])
    x, y = np.meshgrid(np.arange(0, span + step, step), np.arange(0, top + step, step))
    ids = np.arange(x.size).reshape(x.shape)
    eps = np.full((len(y) - 1, x.shape[1] - 1), float(er))
    if not above:
        eps[below // step :] = 1

    def weights(e):
        return (np.pad(e, ((1, 0), (0, 0))) + np.pad(e, ((0, 1), (0, 0)))) / 2

    a = np.r_[ids[:, :-1].ravel(), ids[:-1].ravel()]
    b = np.r_[ids[:, 1:].ravel(), ids[1:].ravel()]
    g = np.r_[weights(eps).ravel(), weights(eps.T).T.ravel()]
    m = coo_matrix((g, (a, b)), shape=(x.size,) * 2).tocsr()
    L = laplacian(m + m.T).tocsr()
    hot = ((x <= 100) & (y >= below) & (y <= below + 35)).ravel()
    ground = ((y == 0) | ((y == top) & bool(above))).ravel()
    free = ~(hot | ground)
    potential = hot.astype(float)
    potential[free] = spsolve(L[free][:, free], -(L @ potential)[free])
    return float(2 * 8.8541878128e-12 * potential @ (L @ potential))


def section(below, above, er):
    vacuum = capacitance(below, above, 1)
    loaded = capacitance(below, above, er) if not above else er * vacuum
    return dict(
        below_um=below,
        above_um=above,
        z_ohm=round(1 / (299792458 * np.sqrt(loaded * vacuum)), 3),
        ps_per_mm=round(1e9 * np.sqrt(loaded / vacuum) / 299792458, 4),
    )


def assess():
    profile = json.loads((HERE / "construction.json").read_text())["signal"]
    g = profile["dielectric_um"]
    assert profile["copper_um"] == [35] * 8
    # In2 and In3 both use ideal In1 and In4 references. Ignore the other signal trace.
    cross = {
        "B.Cu": (g[6], None),
        "In5.Cu": (g[4], g[5]),
        "In2.Cu": (g[1], g[2] + 35 + g[3]),
        "In3.Cu": (g[1] + 35 + g[2], g[3]),
    }
    route = clock.path(HERE.parent / "signal/signal_main.kicad_pcb")
    w = 2 * np.pi * np.arange(1, N // 2, 2) / PERIOD
    cases = []
    profiles = {}
    for er in (3.8, 4.2, 4.6):
        lines = {k: section(*v, er) for k, v in cross.items()}
        profiles[str(er)] = lines
        for driver, header, load in product((10, 25, 40), (1, 6), (5, 15)):
            v = np.ones_like(w, dtype=complex)
            current = 1j * w * load * 0.001
            for row in reversed(route["sections"]):
                line = lines[row["layer"]]
                angle = w * row["length_mm"] * line["ps_per_mm"] / 1000
                c, s, z = np.cos(angle), 1j * np.sin(angle), line["z_ohm"]
                v, current = c * v + z * s * current, s * v / z + c * current
                node = row["start"]
                current += (
                    1j * w * (0 if node == "A_R214.2" else 0.5 if node == "via" else header) * 0.001 * v
                )
            for rs, rise in product((33, 47), (0.5, 1.0, 2.0)):
                h = 1 / (v + (driver + rs) * current)
                cases.append(
                    dict(
                        er=er,
                        driver_ohm=driver,
                        header_pF=header,
                        load_pF=load,
                        series_ohm=rs,
                        rise_ns=rise,
                        **metrics(*pulse(h, rise)),
                    )
                )
    summary = {}
    for rs in (33, 47):
        subset = [r for r in cases if r["series_ohm"] == rs]
        summary[rs] = dict(
            cases=len(subset),
            over_110_percent=sum(r["peak_fraction"] > 1.10 for r in subset),
            worst_peak=max(subset, key=lambda r: r["peak_fraction"]),
            slowest_settle=max(subset, key=lambda r: r["settle10_ns"]),
            multiple_crossings=sum(r["half_level_crossings"] > 1 for r in subset),
        )
    return dict(
        sha256=route["board_sha256"],
        trace_mm=round(sum(r["length_mm"] for r in route["sections"]), 5),
        vias=route["vias"],
        inline_pads=route["pads"][1:-1],
        profiles=profiles,
        summary=summary,
    )


if __name__ == "__main__":
    (HERE / "signal_integrity.json").write_text(json.dumps(assess(), indent=2) + "\n")
