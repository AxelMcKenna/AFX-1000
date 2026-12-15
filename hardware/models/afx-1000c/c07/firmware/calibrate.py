"""Convert four measured dry/processed RMS pairs to an F06 C07 header."""

import csv
import math
import sys
from pathlib import Path


def header(rows):
    gains = {}
    for row in rows:
        key = row["mode"], row["channel"]
        if key in gains:
            raise ValueError("Duplicate range/channel")
        dry, wet = float(row["dry_v"]), float(row["wet_v"])
        nominal = {"master": 1.228, "send": 0.316}[key[0]]
        if not nominal * 0.8 < dry < nominal * 1.2 or not 0 < wet < 2:
            raise ValueError("Use a stable nominal-level sine")
        gain = dry / wet
        if abs(20 * math.log10(gain)) > 3.0:
            raise ValueError("Check relay, codec scale and wiring before trimming")
        gains[key] = gain
    keys = [(m, c) for m in ("master", "send") for c in ("L", "R")]
    if set(keys) != set(gains):
        raise ValueError("Need exactly master and send, L and R")
    vals = ["%.8ff" % gains[k] for k in keys]
    return "#pragma once\ninline constexpr float c07Trim[2][2] = {{%s, %s}, {%s, %s}};\n" % tuple(vals)


if __name__ == "__main__":
    with Path(sys.argv[1]).open() as data:
        result = header(csv.DictReader(data))
    Path(__file__).with_name("Trim.h").write_text(result)
