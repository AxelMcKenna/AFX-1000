"""Re-extract W supply paths and repeat C49's simultaneous load test."""

import itertools
import json
from types import SimpleNamespace

import c22_dc
import c46_dc as dc
import c48_source
import c53_ports as layout
from c37_shop import table
from c49_fault import MAX_MA, MIN_MA

ROOT = dc.BASE / "c53"


def check(save=False, mesh=False):
    path = ROOT / "copper.json"
    if mesh:
        power = SimpleNamespace(
            BOARDS={"W": layout.BOARDS["W"]},
            NETS={k: v for k, v in layout.NETS.items() if k.startswith("W.")},
        )
        data = dc.extract(power, "--c53")
        data["A"] = json.loads((dc.BASE / "c47/copper.json").read_text())["A"]
        if save:
            path.write_text(json.dumps(data, indent=2) + "\n")
        assert data == json.loads(path.read_text())
    data = dc.circuits(ROOT, layout)
    data["P"], _ = c48_source.panel_network()
    data["W"].update(reference_A=0.000381, divider_A=0.000135, divider_fraction=6190 / 18790)
    sweep = c48_source.overlap(data, (MIN_MA, MAX_MA))
    table(ROOT / "overlap.csv", sweep, save)
    return dict(overlap=sweep[-1], layout_mV=offsets(data))


def offsets(data, *, readings=None):
    # Stress both ends of the display and insert load ranges, including full
    # limiter overlap. DC only. The insert current returns via its reservoir.
    samples = []
    for target, grid, contact, extra, led, insert, boost in itertools.product(
        c22_dc.feedback(),
        (0, 1),
        (10, 20),
        (0, 20),
        (0.03, 0.35),
        (dc.OTHER, MIN_MA, MAX_MA),
        (None, c48_source.LIMIT_HIGH),
    ):
        data["A"]["insert_returns_A"] = {"Q1.2": 0, "Q2.2": 0, "C500.2": insert / 1000}
        result = c22_dc.scenario(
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
        assert result["local_mV"]["start"] > 4500
        if readings is not None:
            readings.append(result["local_mV"])
        d = result["enable_offsets_mV"]
        # Threshold referred to STAR5 at U4. R16's own loss is in the ramp fixture.
        d["rising"] = max(
            (
                abs(d["ref"] * (1 + r / b + r / f) - d["bottom"] * r / b - d["low"] * r / f - d["feed"])
                for r, b, f in itertools.product(
                    (128.05, 130), (499 * 0.998, 499 * 1.002), (309 * 0.998, 309 * 1.002)
                )
            )
        )
        samples.append(d)
    assert len(samples) == 192
    return {k: round(max(abs(s[k]) for s in samples), 6) for k in samples[0]}
