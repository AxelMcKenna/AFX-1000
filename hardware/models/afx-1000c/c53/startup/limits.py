"""What can R15 change before the first 1.90 V crossing? Offline estimates only."""

import argparse
import csv
import io
import json
from concurrent.futures import ThreadPoolExecutor
from itertools import product

from c48.adapter import WINDOWS
from c52.startup.verify import board

from .network import HERE, load, matrix
from .ramp import TRIP, amps, simulate
from .study import CONTACTS, EXTRA

TOL = 0.002
GAIN = 3334
EARLY = 0.4
BUDGET = 110 - 42.02
ADAPTER = WINDOWS[4][2] / 1000
# The adapter test's lower acceptance edge is optimistic as an upper
# comparison for U1 alone. Upstream overhead would lower the allowance.
EDGE = GAIN * 1.12 / (ADAPTER * (1 - TOL))
MAX_R = GAIN * 0.88 * EARLY / (sum(amps(EXTRA)) * (1 + TOL))
# Each alternative changes exactly one input from the early full-load case.
# The final row tests sensitivity to slightly less available current.
CASES = {
    "fitted": (1300, EARLY, 0.85136, 0.030),
    "edge": (EDGE, EARLY, 0.85136, 0.030),
    "lower": (1290, EARLY, 0.85136, 0.030),
    "seed_only_allowance": (1300, EARLY, 0.500, 0.030),
    "lighter_display": (1300, EARLY, 0.85136, 0.006),
    "lower_less_current": (1290, 0.397, 0.85136, 0.030),
}


def bounds(r):
    return GAIN * 0.88 / (r * (1 + TOL)), GAIN * 1.12 / (r * (1 - TOL))


def cases():
    return product(CASES, (0, 1), CONTACTS, (False, True), (2, 1))


def run(data, case):
    key, g, contact, fast, dt = case
    r, fold, seed, display = CASES[key]
    loads = amps(EXTRA)
    loads[:2] = seed, display
    result = simulate(
        (matrix(data, g, contact) / 1000, (1.7, 1.7), fold, EXTRA, fast, dt),
        trip=bounds(r)[0],
        duration=BUDGET / 1000,
        loads=loads,
    )
    return dict(
        case=key,
        grid=g,
        contact_mOhm=contact,
        slew=result["slew"],
        step_us=dt,
        **{k: result[k] for k in ("exit_ms", "observed_bus_V", "seed_V", "charge_error_uC", "loss_5V1_mJ")},
    )


def write(path, rows, save):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    if save:
        path.write_text(stream.getvalue())
    assert path.read_text() == stream.getvalue(), path


def main(spice, save):
    assert 42.01 < board() < 42.02 and abs(bounds(1300)[0] - TRIP) < 1e-12
    assert ADAPTER == 2.88 and EDGE < MAX_R < 1300
    parts = {p["ref"]: p for p in json.loads((HERE.parent / "power/components.json").read_text())}
    assert parts["U1"]["part"] == "TPS259474LRPWR" and parts["R15"]["part"] == "1.30k 0.1%"
    data = load()
    path = HERE / "limits-trials.csv"
    if spice:
        with ThreadPoolExecutor(4) as pool:
            rows = list(pool.map(lambda case: run(data, case), cases()))
    else:
        with path.open() as stream:
            rows = [
                {
                    k: v
                    if k in ("case", "slew")
                    else int(v)
                    if k in ("grid", "contact_mOhm", "step_us")
                    else float(v)
                    for k, v in row.items()
                }
                for row in csv.DictReader(stream)
            ]
    for row, (key, g, contact, fast, dt) in zip(rows, cases(), strict=True):
        assert tuple(row.values())[:5] == (key, g, contact, "fast" if fast else "slow", dt)
        assert 0 <= row["charge_error_uC"] < 0.01
        assert 0 < row["seed_V"] < row["observed_bus_V"] < 1.91
        assert 0 < row["loss_5V1_mJ"] < 330
        if key in ("fitted", "edge", "lower_less_current"):
            assert row["exit_ms"] == -1 and row["observed_bus_V"] < 1.90
        else:
            assert 0 < row["exit_ms"] < BUDGET and row["observed_bus_V"] >= 1.90
    summary = []
    for key, (r, fold, seed, display) in CASES.items():
        lo, hi = bounds(r)
        group = [row for row in rows if row["case"] == key]
        shifts = [
            1000 * abs(a["exit_ms"] - b["exit_ms"]) for a, b in zip(group[::2], group[1::2], strict=True)
        ]
        assert max(shifts) < 1
        summary.append(
            dict(
                case=key,
                nominal_ohm=round(r, 6),
                fold_pct=round(100 * fold, 1),
                seed_mA=round(seed * 1e3, 2),
                display_mA=round(display * 1e3, 2),
                high_trip_mA=round(hi * 1e3, 4),
                early_limit_mA=round(lo * fold * 1e3, 4),
                spare_mA=round(1e3 * (lo * fold - seed - display - 0.020 - EXTRA), 5),
                latest_exit_ms=max(v["exit_ms"] for v in group),
                lowest_observed_V=min(v["observed_bus_V"] for v in group),
                highest_observed_V=max(v["observed_bus_V"] for v in group),
                max_shift_us=round(max(shifts), 4),
            )
        )
    write(path, rows, save)
    write(HERE / "limits.csv", summary, save)
    print(len(rows), "runs. Static nominal range in ohms", EDGE, MAX_R)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spice", action="store_true")
    p.add_argument("--save", action="store_true")
    a = p.parse_args()
    if not __debug__ or (a.save and not a.spice):
        p.error("Enable assertions and use --spice when saving")
    main(a.spice, a.save)
