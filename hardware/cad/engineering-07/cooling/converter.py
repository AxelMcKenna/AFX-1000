"""Reduce a settled four-wire U20/L20 measurement. Inputs include absolute error bounds."""

import csv
import json
import math
import sys
from pathlib import Path

from design import HERE, read

FIELDS = ("vin", "iin", "vout", "iout")


def reduce_row(row):
    pairs = []
    for field in FIELDS:
        value = float(row[field])
        err = float(row["err_" + field])
        if not (math.isfinite(value) and math.isfinite(err) and 0 <= err < value):
            raise ValueError(field)
        pairs.append((value - err, value, value + err))
    powers = [tuple(v * i for v, i in zip(pairs[n], pairs[n + 1])) for n in (0, 2)]
    pin, pout = powers
    if pout[1] >= pin[1]:
        raise ValueError("Check polarity, offsets and branch isolation")
    eff_lower = pout[0] / pin[2]
    loss_upper = pin[2] - pout[0]
    allocation = read(HERE / "layout.json")["contacts"]["P_U20"]["watts"]
    return dict(
        input_W=pin[1],
        output_W=pout[1],
        loss_W=pin[1] - pout[1],
        efficiency=pout[1] / pin[1],
        efficiency_lower=eff_lower,
        loss_upper_W=loss_upper,
        within_loss_screen=loss_upper <= allocation and eff_lower >= 0.85,
    )


def study():
    d = read(HERE / "layout.json")
    watts = d["contacts"]["P_U20"]["watts"]
    pout = watts * 0.85 / 0.15
    # Fixed output, no assumed change to the heat used in the plate calculation.
    cases = {str(pct): round(pout * (100 / pct - 1), 4) for pct in [82, 85, 88, 90, 92]}
    ratio = 0.8 * 0.4 / 0.7 + 0.2
    return dict(
        stage="P_U20 + P_L20 and local losses",
        estimated_output_W=round(pout, 4),
        efficiency_percent_to_stage_W=cases,
        return_trace_resistance_ratio=round(ratio, 5),
        loss_credit_in_thermal_model_W=0,
    )


if __name__ == "__main__":
    if len(sys.argv) == 1:
        (HERE / "converter.json").write_text(json.dumps(study(), indent=2) + "\n")
    else:
        with Path(sys.argv[1]).open() as f:
            rows = [reduce_row(row) for row in csv.DictReader(f)]
        if not rows:
            raise ValueError("No converter measurements")
        print(json.dumps(rows, indent=2, allow_nan=False))
