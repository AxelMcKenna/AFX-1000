"""Test whether residual REG5 alone can keep an EN divider asserted."""

import math
from itertools import product


def decay(parts, edges):
    by_ref = {p["ref"]: p["part"] for p in parts}
    for ref, k in {"R17": 22.1, "R18": 2.43, "R22": 12.6, "R23": 11.3}.items():
        assert by_ref[ref] == f"{k}k 0.1%"
    # kΩ, mA, µF and ms. Nominal passive paths in parallel. Treat U15 as
    # open below 2.45 V for a second limiting case, not a guaranteed UVLO.
    r = 1 / (1 / 24.53 + 1 / 23.9 + 1 / 43)
    rows = []
    for cap, load in product((50, 108), (0, 25.53)):

        def at(v):
            high = max(2.45, v)
            return r * cap * (math.log((5.17 + load * r) / (high + load * r)) + math.log(high / v))

        assert at(edges[0][1]) > at(edges[1][0])
        rows.append(
            dict(
                cap_uF=cap,
                load_above_2V45_mA=load,
                above_all_rising_ms=round(at(edges[1][0]), 3),
                below_all_falling_ms=round(at(edges[0][1]), 3),
            )
        )
    return rows
