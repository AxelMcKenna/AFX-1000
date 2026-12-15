"""Offline steady-current checks for the C46-M1 insert after independent fixture clearance."""

import csv
import io
import itertools
import math
from pathlib import Path

STATES = {"dry": (False, False), "main": (True, False), "send_dry": (False, True), "send": (True, True)}
CORNERS = list(itertools.product(("room", "hot"), STATES))
VALUES = "total_mA u39_mV k1_mV k1_ohm k3_mV ballast_mV ballast_ohm".split()
FIELDS = ["serial", "condition", "state", *[s for v in VALUES for s in (v, v + "_error")], "evidence"]


def template():
    f = io.StringIO()
    out = csv.writer(f, lineterminator="\n")
    out.writerow(FIELDS)
    for temp, state in CORNERS:
        out.writerow(["", temp, state] + [""] * (len(FIELDS) - 3))
    return f.getvalue()


def review(stream, pickup):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError("Use operating.csv columns in order")
    flags = []
    results = {}
    windings = {}
    serials = set()
    for i, row in enumerate(reader, 2):
        if None in row or not all(v and v.strip() for v in row.values()):
            raise ValueError(f"Incomplete operating row {i}")
        serials.add(row["serial"].strip())
        corner = (row["condition"], row["state"])
        tag = " ".join(corner)
        if corner not in CORNERS or tag in results:
            raise ValueError(f"Unexpected or duplicate operating condition on line {i}")
        k1, k3 = STATES[corner[1]]
        intervals = {}
        for name in VALUES:
            v, e = float(row[name]), float(row[name + "_error"])
            if not (math.isfinite(v) and math.isfinite(e) and e > 0 and v >= 0 and math.isfinite(v + e)):
                raise ValueError(f"Invalid {name} or uncertainty on line {i}")
            intervals[name] = (max(0, v - e), v + e)
        total, rail, v1, r1, v3, vb, rb = (intervals[n] for n in VALUES)
        if not (
            80.36 <= rb[0] <= rb[1] <= 83.64 and 166.7 * 0.9 * 0.908 <= r1[0] <= r1[1] <= 166.7 * 1.1 * 1.248
        ):
            raise ValueError(f"Check ballast or K1 resistance and winding range on line {i}")

        def flag(message):
            flags.append(tag + " " + message)

        if total[1] > 95 or total[0] <= 0:
            flag("check 95 mA running allocation")
        if rail[0] < 4770 or rail[1] > 5250:
            flag("check U39 output")
        for ref, on, volts, off_limit, ceiling in (("K1", k1, v1, 250, 5250), ("K3", k3, v3, 300, 4000)):
            if on:
                if volts[0] <= pickup[corner[0], ref] or volts[1] > ceiling:
                    flag(ref + " check winding drive")
            elif volts[1] >= off_limit:
                flag(ref + " check release or residual drive")
        if v3[0] + vb[0] > rail[1] or v1[0] > rail[1]:
            flag("inconsistent series or rail voltage")
        if k3 and v3[1] + vb[1] > 5250:
            flag("K3 series voltage beyond envelope")
        a = (v1[0] / r1[1], v1[1] / r1[0])
        b = (vb[0] / rb[1], vb[1] / rb[0])
        if k3:
            if not b[0] or v3[0] > b[1] * (180 * 1.1 * 1.248) or v3[1] < b[0] * (180 * 0.9 * 0.908):
                flag("K3 current inconsistent with its voltage")
        elif vb[1] >= 300:
            flag("unexpected ballast drop with K3 off")
        if k1:
            windings[tag, "K1"] = r1
        if k3 and b[0] > 0:
            windings[tag, "K3"] = (v3[0] / b[1], v3[1] / b[0])
        # Upper bound subtracts the smallest credible winding currents.
        lower, upper = total[0] - a[1] - b[1], total[1] - a[0] - b[0]
        if lower < 0 or upper > 25.5:
            flag("check electronics allowance and simultaneous measurements")
        # Six mA is below the four passive branches at 4.75 V, allowing
        # divider error and sense loading. Investigate apparent missing loads.
        if upper < 6:
            flag("check both bleeds, dividers and current measurement")
        results[tag] = dict(
            non_coil_mA=[round(lower, 4), round(upper, 4)], running_margin_mA=round(95 - total[1], 4)
        )
    if len(serials) != 1 or len(results) != len(CORNERS):
        raise ValueError("Require all eight operating records for one serial")
    return dict(serial=serials.pop(), flags=flags, states=results, windings=windings)


def tests():
    assert Path(__file__).with_suffix(".csv").read_text() == template()
    pickup = {(condition, r): v for condition in ("room", "hot") for r, v in [("K1", 3750), ("K3", 2550)]}

    def sample(change=None):
        f = io.StringIO()
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        for condition, state in CORNERS:
            a, b = STATES[state]
            r = 167 if condition == "room" else 190
            values = (8 + 4900 * a / r + 1550 * b / 82, 4920, 4900 * a, r, 3350 * b, 1550 * b, 82)
            row = dict(serial="test", condition=condition, state=state, evidence="synthetic")
            for key, value, error in zip(VALUES, values, (0.1, 5, 5, 1, 5, 5, 0.2), strict=True):
                row[key] = value
                row[key + "_error"] = error
            if change and state == "send" and condition == "hot":
                row.update(change)
            w.writerow(row)
        f.seek(0)
        return f

    assert not review(sample(), pickup)["flags"]
    for change in (
        dict(total_mA=94.95),
        dict(total_mA=76),
        dict(total_mA=47),
        dict(k3_mV=2540),
        dict(ballast_mV=50),
        dict(k1_mV=3753),
        dict(u39_mV=4774),
    ):
        assert review(sample(change), pickup)["flags"], change
    for bad in (
        sample(dict(serial="other")),
        sample(dict(state="dry")),
        sample(dict(total_mA="NaN")),
        sample(dict(ballast_ohm_error=0)),
        sample(dict(k1_ohm=0)),
        io.StringIO(template()),
    ):
        try:
            review(bad, pickup)
        except ValueError:
            continue
        raise AssertionError("Accepted invalid current record")
