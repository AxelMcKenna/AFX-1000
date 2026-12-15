"""Rerun the C49 load and fault cases with the C51 population on W."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import c40_fault
import c46_fault
import c49_fault

ROOT = Path(__file__).resolve().parent / "c51"


def deck(rev, *args):
    assert rev == "C51"
    s = c49_fault.deck("C49", *args)
    early = args[-1].startswith("early")
    threshold = 1.67 * (0.985 if early else 1.015)
    half = 0 if early else threshold * 0.025 / 2
    leakage = "-4.5u*min(1,max(0,v(prot)-v(on)))" if early else "4.5u*min(1,max(0,10*v(on)))"
    timer = f"""C34 prot 0 100n
* Total leakage at ON including U14. Taper sink leakage near ground and source leakage near VDD.
Bon on 0 I={leakage}
R35 prot deadline {68100 * (1.015 if early else 0.985)}
Ileak deadline 0 {-6.5 if early else 6.5}u
Cload deadline 0 50p
Sgood prot good on 0 sense
.model sense sw(ron=1 roff=1e12 vt={threshold + half} vh={half})
"""
    s = s[: s.index("R34 run filt")] + timer + s[s.index("Rgood good") :]
    for old, new in (
        ("C1 on 0 1u", "C1 on 0 0.8u" if early else "C1 on 0 1.2u"),
        (
            "u(0.13-v(elapsed))" if early else "u(0.27-v(elapsed))",
            "u(0.18-v(elapsed))" if early else "u(0.42-v(elapsed))",
        ),
    ):
        assert s.count(old) == 1
        s = s.replace(old, new)
    return s.replace("C49 ", "C51 ", 1)


def cases():
    for case in c49_fault.sweep(c46_fault.MODES):
        yield ("C51", *case[1:])


def fine():
    for case in c49_fault.fine():
        yield ("C51", *case[1:])


def verify(spice=False, save=False):
    def run(factory, step):
        with ThreadPoolExecutor(4) as pool:
            return list(pool.map(lambda c: c40_fault.run(c, step, generate=deck), factory()))

    sweeps = (("trip.csv", cases, 20), ("fine.csv", fine, 5))
    return c46_fault.validate(ROOT, sweeps, run, spice, save, 768, 64)
