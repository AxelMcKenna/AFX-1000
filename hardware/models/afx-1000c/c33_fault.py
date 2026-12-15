"""Run C29 switch and negative-control tests with the C33 overvoltage divider."""

from pathlib import Path

import c29_fault as prior

ROOT = Path(__file__).resolve().parent / "c33"
DIVIDER = (12600, 11300)


def settings():
    for rev, *case in prior.settings():
        yield ("C33" if rev == "C29" else rev, *case)


def deck(rev, *case):
    s = prior.deck("C29" if rev == "C33" else rev, *case)
    old = "R22 reg ovi 10020\nR23 ovi 0 8942.08"
    assert s.count(old) == 1
    a, b = DIVIDER
    return s.replace(old, f"R22 reg ovi {a * 1.002:g}\nR23 ovi 0 {b * 0.998:g}").replace("C29 ", "C33 ", 1)


def simulate(args):
    return prior.run(args, deck)


def check(spice=False, save=False):
    return prior.check(spice, save, root=ROOT, cases=settings, simulate=simulate)


if __name__ == "__main__":
    print(check(True, True))
