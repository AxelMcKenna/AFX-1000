"""Re-run the C46 forward-only fixtures with C49 population and independent timer corners."""

import itertools
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c40_fault as fixture
import c46_fault

ROOT = Path(__file__).resolve().parent / "c49"
MIN_MA, MAX_MA = 230, 305
CHARGE = 65


def deck(rev, mode, v, c, trip, rc, edge):
    assert rev == "C49"
    timing, current = edge.split("_")
    text = c46_fault.deck("C46", mode, v, c, trip, rc, timing)
    old = 0.362 if timing == "early" else 0.456
    limit = (MIN_MA if current == "lo" else MAX_MA) / 1000
    for src, dest in [
        ("C45 + C46 ", "C49 "),
        ("Cout ins 0 124.83u", f"Cout ins 0 {CHARGE - 5.17}u"),
        (f"min({old},max", f"min({limit},max"),
        (f"v(limited)-{old * 0.135})", f"v(limited)-{limit * 0.135})"),
    ]:
        assert text.count(src) == 1, src
        text = text.replace(src, dest)
    return text


def run(case, step=20):
    return fixture.run(case, step, generate=deck)


def sweep(modes):
    for v, c, timing, current, trip, rc in itertools.product(
        (4.55, 5.45), (50, 108), ("early", "late"), ("lo", "hi"), (0, 1), (0, 1)
    ):
        for mode in modes:
            yield "C49", mode, v, c, trip, rc, timing + "_" + current


def fine():
    for case in sweep(
        ("inrush", "full", "idle_15", "idle_18", "remote_36", "brief_15", "stress_15", "cold_15")
    ):
        _, mode, v, c, trip, rc, _ = case
        if (v, c) == (5.45, 108) and rc == int(mode.startswith("remote")):
            yield case


def rerun(factory, step):
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(lambda c: run(c, step), factory()))


def verify(spice=False, save=False):
    tests = (("trip.csv", lambda: sweep(c46_fault.MODES), 20), ("fine.csv", fine, 5))
    return c46_fault.validate(ROOT, tests, rerun, spice, save, 768, 64)
