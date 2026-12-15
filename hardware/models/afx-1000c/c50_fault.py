"""Rerun the C49 load and fault cases with the C50 population on W."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c40_fault
import c46_fault
import c49_alt
import c49_fault

ROOT = Path(__file__).resolve().parent / "c50"


def deck(rev, *args):
    assert rev == "C50"
    s = c49_alt.deck("C49", *args, threshold=3.08)
    early = args[-1].startswith("early")
    for old, new in (
        (
            "R34 run filt 6707.85" if early else "R34 run filt 6912.15",
            "R34 run filt 9980" if early else "R34 run filt 10020",
        ),
        ("C34 filt 0 5u" if early else "C34 filt 0 12u", "C34 filt 0 4.1u" if early else "C34 filt 0 4.9u"),
        ("C1 on 0 1u", "C1 on 0 0.9u" if early else "C1 on 0 1.1u"),
    ):
        assert s.count(old) == 1
        s = s.replace(old, new)
    return s.replace("C49 ", "C50 ", 1)


def cases():
    for case in c49_fault.sweep(c46_fault.MODES):
        yield ("C50", *case[1:])


def fine():
    for case in c49_fault.fine():
        yield ("C50", *case[1:])


def verify(spice=False, save=False):
    def run(factory, step):
        with ThreadPoolExecutor(4) as pool:
            return list(pool.map(lambda c: c40_fault.run(c, step, generate=deck), factory()))

    sweeps = (("trip.csv", cases, 20), ("fine.csv", fine, 5))
    return c46_fault.validate(ROOT, sweeps, run, spice, save, 768, 64)
