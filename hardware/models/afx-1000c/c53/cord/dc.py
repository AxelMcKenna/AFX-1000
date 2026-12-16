"""Check the effect of J4 length changes on the C53 board model at low input."""

from itertools import product

import c21_dc
import c22_dc
import c48_source
import c53_dc
from c53.startup.network import load, matrix
from c53.startup.ramp import equilibrium
from c53.startup.study import CONTACTS, EXTRA, PROFILES

from .fit import ERRORS, SPANS


def evaluate(lengths):
    data = c53_dc.dc.circuits(c53_dc.ROOT, c53_dc.layout)
    data["P"], _ = c48_source.panel_network()
    data["P"]["J4_mm"] = lengths
    data["W"].update(reference_A=0.000381, divider_A=0.000135, divider_fraction=6190 / 18790)
    rows = []
    for target, grid, contact, extra, led, insert, boost in product(
        c22_dc.feedback(),
        (0, 1),
        (10, 20),
        (0, 20),
        (0.03, 0.35),
        (c53_dc.dc.OTHER, c53_dc.MIN_MA, c53_dc.MAX_MA),
        (None, c48_source.LIMIT_HIGH),
    ):
        data["A"]["insert_returns_A"] = {"Q1.2": 0, "Q2.2": 0, "C500.2": insert / 1000}
        row = c22_dc.scenario(
            data,
            4845,
            target,
            insert=insert / 1000,
            led=led,
            grid=grid,
            limit=boost,
            contact=contact,
            extra=extra,
            fuse=290,
            coils=False,
        )
        assert row["dc_lead_mOhm"] == c21_dc.resistance((lengths[0], 22, 1), contact)
        v = row["local_mV"]
        rows.append(
            (
                v["Seed"],
                v["VLED"],
                v["VCC"],
                v["boost"],
                abs(row["audio_ground_mV"]),
                abs(row["audio_return_mA"]),
                row["input_A"] * 1000,
            )
        )
    assert len(rows) == 192
    return rows


def check():
    base = evaluate([170] * 4)
    trial = evaluate(SPANS)
    # Independent end errors on each of the four wires.
    lengths = [
        [n + e for n, e in zip(SPANS, delta, strict=True)]
        for delta in product((ERRORS[0], ERRORS[-1]), repeat=4)
    ]
    cases = [evaluate(row) for row in lengths]
    samples = [r for c in cases + [trial] for r in c]

    def summary(rows):
        return dict(
            zip(
                (
                    "seed_min_mV",
                    "led_min_mV",
                    "vcc_min_mV",
                    "boost_min_mV",
                    "audio_ground_max_mV",
                    "audio_return_max_mA",
                    "input_max_mA",
                ),
                [
                    round(float((min if i < 4 else max)(vs)), 6)
                    for i, vs in enumerate(zip(*rows, strict=True))
                ],
                strict=True,
            )
        )

    candidate = summary(samples)
    assert candidate["seed_min_mV"] > 4250 and min(candidate["led_min_mV"], candidate["vcc_min_mV"]) > 4350
    assert candidate["boost_min_mV"] > 4450 and candidate["input_max_mA"] < c48_source.BREAKER * 1000
    return dict(
        startup=boundary([SPANS, *lengths]),
        per_set=len(base),
        trial_sets=len(cases) + 1,
        reference=summary(base),
        trial=candidate,
        largest_seed_drop_mV=round(
            float(max(a[0] - b[0] for rows in cases + [trial] for a, b in zip(base, rows, strict=True))), 6
        ),
    )


def boundary(sets):
    """Does the revised distribution of resistance reverse any static foldback result?"""
    data = load()
    shifts = []
    margins = []
    for g, contact in product((0, 1), CONTACTS):
        ref = matrix(data, g, contact)
        assert (ref == matrix(data, g, contact, j4_mm=[170] * 4)).all()
        for lengths in sets:
            trial = matrix(data, g, contact, j4_mm=lengths)
            for profile, voltage in product(PROFILES, (1.8, 1.9, 2.0)):
                old, new = [
                    equilibrium(z / 1000, profile, 0.4, EXTRA, voltage)["headroom_mA"] for z in (ref, trial)
                ]
                assert old * new > 0
                shifts.append(abs(old - new))
                if voltage == 1.9 and profile == (1.7, 1.9):
                    margins.append(new)
    return dict(
        comparisons=len(shifts),
        max_change_mA=round(float(max(shifts)), 6),
        marginal_case_min_mA=round(float(min(margins)), 6),
        marginal_case_max_mA=round(float(max(margins)), 6),
    )
