"""Recheck the C53 foldback study from the model directory, optionally solving all fixtures."""

import argparse
import csv
import json
from itertools import product

import numpy as np
from c52.startup.verify import board, dump
from c53.startup import limits, trace
from c53.startup.chart import chart
from c53.startup.network import HERE, load, matrix
from c53.startup.ramp import TRIP, equilibrium
from c53.startup.study import CONTACTS, EXTRA, PROFILES, cases, sweep


def read():
    with (HERE / "trials.csv").open() as f:
        return [
            {
                k: v if k == "slew" else int(v) if k in ("contact_mOhm", "grid", "fold_pct") else float(v)
                for k, v in r.items()
            }
            for r in csv.DictReader(f)
        ]


def verify(data, rows):
    # Only necessary timing condition. The downstream converter cannot
    # reach regulation before the input has passed the foldback point.
    assert 42.01 < board() < 42.02
    clock = 110 - 42.02
    assert len(rows) == 192
    for args, row in zip(cases(data), rows, strict=True):
        g, r, _, (seed, other), fold, extra, fast, dt = args
        assert tuple(row.values())[:8] == (
            g,
            r,
            seed,
            other,
            round(100 * fold),
            extra * 1000,
            "fast" if fast else "slow",
            dt,
        )
        assert 0 <= row["charge_error_uC"] < 0.01
        if row["exit_ms"] < 0:
            assert row["exit_ms"] == -1 and 1.75 < row["observed_bus_V"] < 1.78
        else:
            assert 1.9 <= row["observed_bus_V"] < 1.902
            assert 0 < row["exit_ms"] <= row["exposure_ms"] + 0.00001
    delta = max(abs(a["exit_ms"] - b["exit_ms"]) for a, b in zip(rows[::2], rows[1::2], strict=True))
    assert delta < 0.0001
    summary = []
    for fold, profile, speed in product((40, 60), PROFILES, ("fast", "slow")):
        group = [
            r
            for r in rows
            if (r["fold_pct"], r["seed_knee_V"], r["other_knee_V"], r["slew"]) == (fold, *profile, speed)
        ]
        assert len(group) == 12
        lo = min(r["exit_ms"] for r in group)
        hi = max(r["exit_ms"] for r in group)
        status = "stalled" if hi < 0 else "late" if lo > clock else "crossed"
        if status == "crossed":
            assert 0 < lo <= hi < clock
        assert status == (
            "stalled"
            if fold == 40 and profile == (1.7, 1.7)
            else "late"
            if fold == 40 and profile == (1.7, 1.9)
            else "crossed"
        )
        summary.append(
            dict(
                fold_pct=fold,
                seed_knee_V=profile[0],
                other_knee_V=profile[1],
                slew=speed,
                earliest_ms=lo,
                latest_ms=hi,
                screen=status,
                peak_integral_mJ=max(r["loss_5V1_mJ"] for r in group),
            )
        )
    return summary, dict(
        cases=len(rows),
        max_step_shift_us=round(delta * 1000, 4),
        max_charge_residual_uC=max(r["charge_error_uC"] for r in rows),
        time_left_ms=round(clock, 3),
        assumed_limit_mA=round(0.4 * TRIP * 1000, 6),
    )


def static(data):
    results = []
    for g, r, profile, exit_v in product((0, 1), CONTACTS, PROFILES, (1.8, 1.9, 2.0)):
        z = matrix(data, g, r) / 1000
        q = equilibrium(z, profile, 0.4, EXTRA, exit_v)
        results.append(
            dict(
                grid=g,
                contact_mOhm=r,
                seed_knee_V=profile[0],
                other_knee_V=profile[1],
                exit_V=exit_v,
                **{k: round(float(v), 6) for k, v in q.items()},
            )
        )
        # Check linear solution independently for unsaturated loads.
        if exit_v <= min(profile):
            a = np.array([0.85136, 0.03, 0.02 + EXTRA, 0]) / np.array([profile[0], *([profile[1]] * 3)])
            current = np.linalg.solve(np.eye(4) + np.diag(a) @ z, a * exit_v)
            assert abs(sum(current) * 1000 - q["load_mA"]) < 1e-8
    baseline = equilibrium(np.zeros((4, 4)), (1.9, 1.9), 0.4, 0)
    assert -0.42 < baseline["headroom_mA"] < -0.41
    return results


def main(save, mesh, spice):
    data = load(mesh)
    rows = sweep(data) if spice else read()
    summary, checks = verify(data, rows)
    outputs = {
        "trials.csv": dump(rows),
        "summary.csv": dump(summary),
        "static.csv": dump(static(data)),
        "checks.json": json.dumps(checks, indent=2) + "\n",
        "timing.svg": chart(summary),
    }
    for name, content in outputs.items():
        if save:
            (HERE / name).write_text(content)
        assert (HERE / name).read_text() == content, name
    print(checks)
    trace.test()
    limits.main(spice=spice, save=save and spice)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("save", "mesh", "spice"):
        p.add_argument("--" + name, action="store_true")
    if not __debug__:
        p.error("Enable assertions.")
    main(**vars(p.parse_args()))
