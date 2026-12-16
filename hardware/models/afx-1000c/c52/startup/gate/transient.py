"""Imposed cold ramp, cutoff, rearm and sag checks of the candidate enable path."""

import itertools
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def simulate(deck):
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "gate.cir").write_text(deck)
        result = subprocess.run(
            ["ngspice", "-b", "gate.cir"], cwd=path, capture_output=True, text=True, check=True
        )
        if "aborted" in result.stderr.lower() or not (path / "samples").exists():
            raise ValueError(result.stderr[-400:])
        values = np.loadtxt(path / "samples").T
        assert np.isfinite(values).all() and np.all(np.diff(values[0]) > 0), (
            np.min(np.diff(values[0])),
            path,
        )
        return values


def fixture(args, *, r43=(128.05, 131.95), legs=0.002, extra_mV=0, added_uA=0):
    bound, cap, leak, step = args
    early = bound == "early"
    params = dict(
        a=r43[0 if early else 1],
        b=499 * (1 + legs if early else 1 - legs),
        f=309 * (1 + legs if early else 1 - legs),
        d=309 * (1 + legs if early else 1 - legs),
        p=68.1 * (0.985 if early else 1.015),
    )
    lines = (HERE / "gate.cir").read_text().splitlines()
    for idx, line in enumerate(lines):
        if line.startswith(".param a="):
            lines[idx] = ".param " + " ".join(f"{k}={v}k" for k, v in params.items())
        elif line.startswith(".param bias="):
            lines[idx] = (
                f".param bias={-50 if early else 50}n leak={leak}u trip={2.48175 - extra_mV / 1000 if early else 2.51825 + extra_mV / 1000} clamp={0.171 if early else 0} load={0 if early else 100}u"
            )
        elif line.startswith(".param cen="):
            lines[idx] = (
                f".param cen={cap}p cin={5 if cap == 10 else 25}p cs={65 if early else 120}n rs={98.5 if early else 101.5}"
            )
        elif line.startswith(".tran"):
            lines[idx] = f".tran {step}n 12.1m 0 {step}n"
    if added_uA:
        # Inject the worst additional current during the independent override too.
        i = next(i for i, line in enumerate(lines) if line.startswith("Ben "))
        lines[i] = lines[i].replace("-1u", f"-{1 + added_uA}u")
    return lines


def run(args, **kwargs):
    bound, cap, leak, step = args
    lines = fixture(args, **kwargs)
    t, v, a, s, e, k, i, u = simulate("\n".join(lines) + "\n")
    assert t[-1] >= 0.012099
    rises = np.where((e[:-1] < 1.2) & (e[1:] >= 1.2))[0] + 1
    falls = np.where((e[:-1] > 0.4) & (e[1:] <= 0.4))[0] + 1
    assert len(rises) == len(falls) == 2, (args, t[rises], t[falls])
    start, again = rises
    cutoff, reset = falls
    assert start < cutoff < again < reset and t[start] < 0.006 < t[again] < 0.0062
    held = (t > 0.00601) & (t < 0.00604)
    # Replay with a sag triggered by U4 reaching its high input threshold.
    row = dict(
        corner=bound,
        enable_pF=cap,
        leak_uA=leak,
        step_ns=step,
        on_STAR_V=v[start],
        on_VANA_V=a[start],
        off_STAR_V=v[reset],
        off_VANA_V=a[reset],
        override_ns=(t[cutoff] - 0.0060000005) * 1e9,
        held_mV=max(e[held]) * 1000,
        held_uA=max(i[held]) * 1e6,
        rearm_us=(t[again] - 0.0060500005) * 1e6,
    )
    for us, trigger in [(1, 0.4), (1, 1.2), (100, 1.2)]:
        launch = np.where(e >= trigger)[0][0]
        ts = t[launch]
        stop = ts + 0.0005
        supply = f"Vstar star 0 pwl(0 2.6 100u 2.6 {ts} {v[launch]} {ts + us * 1e-6} {v[launch] - 0.5} {stop} {v[launch] - 0.5})"
        variant = (
            "\n".join(
                supply
                if line.startswith("Vstar ")
                else f".tran {step}n {stop} 0 {step}n"
                if line.startswith(".tran")
                else line
                for line in lines
            )
            + "\n"
        )
        tt, _, aa, _, ee, _, _, _ = simulate(variant)
        assert tt[-1] > stop - 1e-8
        up = np.where(ee >= 1.2)[0][0]
        assert abs(tt[up] - ts) < 8e-6
        row[f"dip_{us}us_{trigger}V_recross"] = int(np.any(ee[up:] < 1.2))
        row[f"dip_{us}us_{trigger}V_en_V"] = min(ee[tt >= ts + 50e-6])
        row[f"dip_{us}us_{trigger}V_vana_V"] = min(aa[up:])
    return {k: round(float(x), 6) if isinstance(x, np.floating) else x for k, x in row.items()}


def sweep():
    cases = itertools.product(("early", "late"), (10, 100), (-12, 12), (100, 25))
    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(run, cases))


def fast_case(args, *, r43=None, legs=0.002):
    bound, tol, extra, leak = args
    early = bound == "early"
    step = 25
    lines = fixture((bound, 100, leak, step), legs=legs)
    resistance = (
        r43[int(not early)]
        if r43 is not None
        else {"standard": (128.05, 131.95), "centered": (129.025, 130.975), "selected": (128.05, 130.0)}[tol][
            int(not early)
        ]
    )
    trip = (2.48175 - extra / 1000) if early else (2.51825 + extra / 1000)
    # Exact 5.355 V in 10 ms slope on the rising section alone.
    for idx, line in enumerate(lines):
        if line.startswith(".param a="):
            lines[idx] = f".param a={resistance}k b=" + line.split(" b=")[1]
        elif line.startswith(".param bias="):
            lines[idx] = line.split(" trip=")[0] + f" trip={trip} clamp=" + line.split(" clamp=")[1]
        elif line.startswith("Vstar "):
            lines[idx] = "Vstar star 0 pwl(0 2.6 100u 2.6 4100u 4.742)"
        elif line.startswith(".tran"):
            lines[idx] = ".tran 25n 4100u 0 25n"
    t, star, vana, _, en, *_ = simulate("\n".join(lines) + "\n")
    (up,) = np.where((en[:-1] < 1.2) & (en[1:] >= 1.2))[0] + 1
    assert t[-1] > 0.004099 and min(en[up:]) >= 1.2
    margin = min(star[up] - 4.05, 4.30 - star[up])
    return dict(
        corner=bound,
        selection=tol,
        R43_kOhm=resistance,
        extra_error_mV=extra,
        leak_uA=leak,
        on_STAR_V=round(float(star[up]), 6),
        on_VANA_V=round(float(vana[up]), 6),
        margin_mV=round(float(margin) * 1000, 4),
    )


def fast_sweep():
    with ThreadPoolExecutor(3) as pool:
        return list(
            pool.map(
                fast_case,
                itertools.product(
                    ("early", "late"), ("standard", "centered", "selected"), (0, 10), (-12, 12)
                ),
            )
        )
