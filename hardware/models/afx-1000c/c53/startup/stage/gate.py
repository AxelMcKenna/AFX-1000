"""Stress the shared REG_EN node with the added TPS22953 EN leakage."""

from concurrent.futures import ThreadPoolExecutor
from functools import partial
from itertools import product
from pathlib import Path

from c52.startup.gate import evaluate, transient
from c53.precision import simulate

HERE = Path(__file__).resolve().parent


def gate(spice, save):
    leg = simulate.TOL
    load = 0.1
    bounds = evaluate.corners(leg, nominal=129, legs=leg, extra_mV=simulate.EXTRA, added_uA=load)
    assert bounds["en_box_margin_nA"][0] > 0
    # The charge box is an analytical bound, not a component rating. Also
    # verify a larger invariant region with extra current on the common node.
    stress = evaluate.corners(
        leg, nominal=129, legs=leg, extra_mV=simulate.EXTRA, added_uA=1, box=(4.70, 5.25)
    )
    assert stress["resistive_uA"][1] < 100
    if spice:
        args = product(("early", "late"), (10, 100), (-12 - load, 12 + load), (100, 25))
        run = partial(transient.run, r43=simulate.R43, legs=leg, extra_mV=simulate.EXTRA, added_uA=load)
        with ThreadPoolExecutor(3) as pool:
            rows = list(pool.map(run, args))
    else:
        rows = simulate.read(HERE / "enable.csv")
    assert len(rows) == 16 and all(abs(row["leak_uA"]) == 12 + load for row in rows)
    table = evaluate.table(rows)
    if save:
        (HERE / "enable.csv").write_text(table)
    assert table == (HERE / "enable.csv").read_text()
    return dict(static=bounds, static_1uA_stress=stress, ramp=evaluate.analyze(rows))
