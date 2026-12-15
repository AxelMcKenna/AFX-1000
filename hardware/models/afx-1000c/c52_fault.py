"""C51 fixture with a lower current divider threshold and two additional loads."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c40_fault
import c46_fault
import c49_fault
import c51_fault

ROOT = Path(__file__).resolve().parent / "c52"
TRIP = (97.0, 108.5)
MODES = (*c46_fault.MODES, "remote_47", "remote_51")


def deck(rev, mode, v, c, trip, rc, edge):
    assert rev == "C52"
    text = c51_fault.deck("C51", mode, v, c, trip, rc, edge)
    old = f"Bjudge17 cmp17 0 V=u(v(avg)-{(0.1185, 0.1315)[trip]})"
    assert text.count(old) == 1
    return text.replace(old, f"Bjudge17 cmp17 0 V=u(v(avg)-{TRIP[trip] / 1000})").replace("C51 ", "C52 ", 1)


def cases():
    for case in c49_fault.sweep(MODES):
        yield ("C52", *case[1:])


def fine():
    for case in c49_fault.fine():
        yield ("C52", *case[1:])
        if case[1] == "remote_36":
            for mode in ("remote_43", "remote_47"):
                yield ("C52", mode, *case[2:])


def verify(spice=False, save=False):
    def run(factory, step):
        with ThreadPoolExecutor(4) as pool:
            return list(pool.map(lambda c: c40_fault.run(c, step, generate=deck), factory()))

    sweeps = (("trip.csv", cases, 20), ("fine.csv", fine, 5))
    return c46_fault.validate(ROOT, sweeps, run, spice, save, 896, 80, thresholds=TRIP)
