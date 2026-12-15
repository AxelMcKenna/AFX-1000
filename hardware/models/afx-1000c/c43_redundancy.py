"""Fault study only. Four series and four parallel elements, independent returns."""

import itertools
import math

import numpy as np
from c37_shop import table
from c43_design import ROOT
from c43_signal import LIMITS, db, transfer

PARTS = [4990] * 4 + [12600] * 4


def estimate(resistors):
    top = sum(resistors[:4])
    if not all(resistors[4:]) or math.isinf(top):
        return 0
    shunts = sum(1 / r for r in resistors[4:])
    if shunts == 0:
        return 1.0
    bottom = 1 / shunts
    return bottom / (top + bottom)


def check(save):
    rows = []
    faults = [("healthy", None)] + list(itertools.product(("short", "open"), range(8)))
    for fault, index in faults:
        gains = []
        for signs in itertools.product((-1, 1), repeat=8):
            r = [nom * (1 + s * 0.002) for nom, s in zip(PARTS, signs, strict=True)]
            if index is not None:
                r[index] = 0 if fault == "short" else math.inf
            gain = estimate(r)
            # Independent four-node solve. Near-open/short finite bounds.
            matrix = np.zeros((4, 4))
            rhs = np.zeros(4)
            for i, x in enumerate(r):
                g = 1 / max(1e-4, min(x, 1e12))
                if i == 0:
                    matrix[0, 0] += g
                    rhs[0] = g
                elif i >= 4:
                    matrix[3, 3] += g
                else:
                    matrix[i - 1 : i + 1, i - 1 : i + 1] += g * np.array([[1, -1], [-1, 1]])
            assert abs(np.linalg.solve(matrix, rhs)[3] - gain) < 1e-7
            gains.append(gain)
        peak = max(gains) * math.sqrt(2) * LIMITS["MAIN"]
        rows.append(
            dict(
                fault=fault,
                element="none"
                if index is None
                else ("series" if index < 4 else "return") + str(1 + index % 4),
                cases=len(gains),
                gain_max=round(max(gains), 7),
                peak_V=round(peak, 6),
            )
        )
    table(ROOT / "fixed-faults.csv", rows, save)
    high = max(r["peak_V"] for r in rows)
    assert 1.6 < high < 1.65
    # Test the limitation. A failed common return defeats all four branches.
    assert estimate([4990] * 4 + [math.inf] * 4) == 1.0
    loaded = 1 / abs(1 + (4 * 4990 + 100) * (4 / 12600 + 1 / 20000 + 2j * np.pi * 1000 * 100e-12))
    return dict(
        topology="Study only. No K2, no bleed. Four 4.99k series, four 12.6k returns.",
        cases=sum(r["cases"] for r in rows),
        maximum_Vpk=high,
        common_return_open_unloaded_Vpk=round(math.sqrt(2) * LIMITS["MAIN"], 5),
        loaded_gain=round(loaded, 6),
        delta_dB={m: round(float(db(loaded / transfer(m, 100, 20000, 100, 1000))), 4) for m in LIMITS},
    )
