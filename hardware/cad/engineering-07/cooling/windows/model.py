"""Compare fully masked and recessed contacts with identical isothermal copper boundaries."""

import json
import sys
from itertools import product

import numpy as np
from board import HERE, WINDOWS

sys.path.insert(0, str(HERE.parent))
from design import read
from post import post_resistance

MASK = 0.020
K_MASK = 0.20
REG = 0.075
POST = 0.20


def fraction(x, y, dx, window):
    if window is None:
        return np.zeros_like(x)
    a, b, c, d = window

    def length(v, lo, hi):
        return np.maximum(0, np.minimum(v + dx / 2, hi) - np.maximum(v - dx / 2, lo))

    return np.clip(length(x, a, c) * length(y, b, d) / dx**2, 0, 1)


def film(window, mask=MASK, k_mask=K_MASK):
    def conductance(x, y, dx, gap, k_gel, half):
        f = fraction(x, y, dx, window)
        # Pocket recess is filled with gel, with no credit for the finish.
        covered = gap / k_gel + mask / k_mask + half
        open_path = (gap + mask) / k_gel + half
        return dx**2 * 0.001 * ((1 - f) / covered + f / open_path)

    return conductance


def relative(ref, center, offset):
    x, y = np.add(center, offset)
    return np.array(WINDOWS[ref]) - [x, y, x, y]


def compare(ref, c, plate, case, dx=0.1, offsets=None):
    h, gap, kg, kc, kb = case
    if offsets is None:
        shift = REG + POST
        offsets = [(0.0, 0.0), *product((-shift, shift), repeat=2)]

    def evaluate(win):
        r = post_resistance(ref, c["size"], gap, kg, kc, kb, dx, interface=film(win))
        return r, plate + c["watts"] * r

    r0, t0 = evaluate(None)
    samples = []
    for offset in offsets:
        win = relative(ref, c["center"], offset)
        r, t = evaluate(win)
        w, l = c["size"]
        overlap = np.maximum(0, np.minimum(win[2:], [w / 2, l / 2]) - np.maximum(win[:2], [-w / 2, -l / 2]))
        samples.append(
            dict(
                offset_mm=offset,
                overlap_mm2=round(float(np.prod(overlap)), 4),
                R_K_W=round(r, 4),
                copper_C=round(t, 3),
            )
        )
    return dict(
        h=h,
        gap_over_mask_mm=gap,
        gap_inside_window_mm=round(gap + MASK, 3),
        k_gel=kg,
        k_ceramic=kc,
        k_bond=kb,
        local_plate_C=plate,
        masked_R_K_W=round(r0, 4),
        masked_C=round(t0, 3),
        samples=samples,
        max_sample_C=max(s["copper_C"] for s in samples),
    )


def run():
    data = read(HERE.parent / "layout.json")
    base = read(HERE.parent / "thermal.json")
    plate = {row["h"]: row["land_C"] for row in base["cases"]}
    out = dict(
        mask_mm=MASK,
        k_mask=K_MASK,
        mask_edge_budget_mm=REG,
        post_edge_budget_mm=POST,
        status="Sensitivity only. Assumes full wetting, isothermal copper and constant film thickness.",
        contacts={},
    )
    for ref in WINDOWS:
        c = data["contacts"][ref]
        cases = {}
        for name, case in [("nominal", (5, 0.15, 6, 150, 3)), ("adverse", (3, 0.21, 4, 130, 2))]:
            cases[name] = compare(ref, c, plate[case[0]][ref], case)
            print(
                ref,
                name,
                cases[name]["masked_C"],
                cases[name]["samples"][0]["copper_C"],
                cases[name]["max_sample_C"],
                flush=True,
            )
        out["contacts"][ref] = cases
    (HERE / "model.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    run()
