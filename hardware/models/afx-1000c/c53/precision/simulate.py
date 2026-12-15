"""C53 precision R43 option. Compare installed bounds against both startup limits."""

import argparse
import csv
import itertools
import json
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

from c52.startup.gate import evaluate, transient

HERE = Path(__file__).resolve().parent
TOL = 0.005
R43 = (128.355, 129.645)
EXTRA = 5


def trials():
    cases = itertools.product(("early", "late"), (10, 100), (-12, 12), (100, 25))
    fast = itertools.product(("early", "late"), ("precision",), (5, 10), (-12, 12))
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(partial(transient.run, r43=R43, legs=TOL, extra_mV=EXTRA), cases))
        quick = list(pool.map(partial(transient.fast_case, r43=R43, legs=TOL), fast))
    return rows, quick


def read(name):
    with (HERE / name).open() as f:
        return [
            {
                k: s if k in ("corner", "selection") else float(s) if "." in s else int(s)
                for k, s in row.items()
            }
            for row in csv.DictReader(f)
        ]


def check(spice=False, save=False):
    rows, quick = trials() if spice else (read("transients.csv"), read("fast.csv"))
    assert len(quick) == 8
    static = evaluate.corners(TOL, nominal=129, legs=TOL, extra_mV=EXTRA)
    # Solve for the adverse reference error at the low extreme with EN at 175 mV.
    a, b, f = R43[0], 499 * (1 + TOL), 309 * (1 + TOL)

    def early(v):
        return v * (1 + a / b + a / f) - a * 0.00005 - 0.175 * a / f

    assert abs(early(2.48175 - EXTRA / 1000) - static["rise_V"][0]) < 1e-6
    assert early(2.47175) < 4.05
    dc = json.loads((HERE.parent / "kit.json").read_text())["dc"]["layout_mV"]
    # Conservative triangle sum across cases. Do not assume leg errors cancel.
    ab = R43[1] / (499 * (1 - TOL))
    af = R43[1] / (309 * (1 - TOL))
    bound = dc["ref"] * (1 + ab + af) + dc["bottom"] * ab + dc["low"] * af + dc["feed"]
    assert (static["rise_V"][0] - 4.05) * 1000 > bound
    results = dict(
        installed_percent=TOL * 100,
        reference_extra_mV=EXTRA,
        static=static,
        static_low_at_10mV_V=round(early(2.47175), 6),
        copper_bound_mV=round(bound, 6),
        spice=evaluate.analyze(rows),
        fast_min_margin_mV={
            str(extra): min(r["margin_mV"] for r in quick if r["extra_error_mV"] == extra)
            for extra in (5, 10)
        },
    )
    assert results["fast_min_margin_mV"]["5"] > bound
    for name, text in [
        ("transients.csv", evaluate.table(rows)),
        ("fast.csv", evaluate.table(quick)),
        ("results.json", json.dumps(results, indent=2) + "\n"),
    ]:
        if save:
            (HERE / name).write_text(text)
        assert (HERE / name).read_text() == text, name
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--save", action="store_true")
    args = p.parse_args()
    if not __debug__ or (args.save and not args.spice):
        p.error("Enable assertions and run --spice when saving.")
    print(json.dumps(check(**vars(args)), indent=2))
