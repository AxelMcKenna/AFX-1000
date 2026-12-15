"""C37D S2 startup charge budget and offline oscilloscope trace review.

Currents in mA, time in ms and charge in µC. No hardware I/O.
"""

import argparse
import csv
import json
import math
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = 125.03  # 125 mA insert plus W sense current
FILTER = 24.67  # shortest accepted time constant
TRIP = 172  # lowest accepted trip
CAP = 125  # effective µF beyond R39
RAIL = 5.17  # steady regulated maximum
FIELDS = ["time_ms", "r39_mA", "insert_V", "avg_V", "trip_V"]


def population():
    """Check electrical connections and incoming tolerances against the actual basket."""
    a, w = (
        {p["ref"]: p for p in json.loads((ROOT / name / "components.json").read_text())}
        for name in ("audio", "power")
    )

    def nets(p):
        return tuple(x["net"] for x in p["pins"])

    def caps(parts, rails):
        return {r for r, p in parts.items() if r.startswith("C") and rails.intersection(nets(p))}

    assert caps(a, {"VIN5", "+5V"}) == {"C30", "C400", "C500", "C501"}
    assert caps(w, {"INSERT5", "LIMITED5"}) == {"C35"}
    assert nets(w["C35"]) == ("LIMITED5", "GND")
    assert nets(w["R39"]) == ("LIMITED5", "INSERT5")
    assert nets(w["J3"]) == ("INSERT5", "GND")
    assert nets(a["J_PWR1"]) == ("VIN5", "GND")
    assert nets(a["F1"]) == ("VIN5", "+5V")
    assert nets(a["R500"]) == ("+5V", "VREF_2V5") and a["R500"]["part"] == "9.1k 0.1%"
    assert nets(a["C502"]) == ("VREF_2V5", "GND")
    assert w["U15"]["part"] == "TPS2553DBVR-1" and w["R38"]["part"] == "64.9k 0.1%"
    assert [w[k]["part"] for k in ("R40", "R41", "R42")] == ["309k 0.1%", "6.19k 0.1%", "8.45k 0.1%"]
    with (ROOT / "sourcing.csv").open() as f:
        basket = {k: r for r in csv.DictReader(f) for k in r["placements"].split()}
    for ref in ("C30", "C400", "C500", "C501", "C35"):
        board, source = ("W.", w) if ref == "C35" else ("A.", a)
        lot = basket[board + ref]
        value, tolerance = ("100uF", "±20%") if ref == "C500" else ("100nF", "±10%")
        assert (
            source[ref]["part"].split()[0] == value
            and lot["value"] == value
            and lot["tolerance"] == tolerance
        )
        assert nets(source[ref]) == (("LIMITED5" if ref == "C35" else "+5V"), "GND")
    # Catalogue + tolerance only. Actual effective C and parasitics remain a bench gate.
    return 100 * 1.20 + 3 * 0.1 * 1.10


def cycles(limit, load, voltage, capacity, retained, gap, tau, initial=BASE):
    """Repeated recharge after an imposed loss. Keep the full load between pulses.

    The discharge that restores the initial voltage is deliberately uncredited.
    This overstates the filtered current for a normal passive discharge.
    """
    charge = capacity * voltage * (1 - retained)
    width = charge / (limit - load)
    rise = (limit - load) * -math.expm1(-width / tau)
    first = load + (initial - load) * math.exp(-width / tau) + rise
    peak = load + rise / -math.expm1(-(width + gap) / tau)
    # Cross-check the periodic solution against 300 explicit cycles.
    value = load
    for _ in range(300):
        maximum = limit + (value - limit) * math.exp(-width / tau)
        value = load + (maximum - load) * math.exp(-gap / tau)
    assert math.isclose(peak, maximum, abs_tol=1e-7)
    return width, first, peak


def study():
    incoming = population()
    charge = CAP * RAIL
    assert incoming < CAP
    assert 25.230 / (64.9 * 1.002) ** 1.016 > 0.362 and 22.980 / (64.9 * 0.998) ** 0.94 < 0.456
    # Allow 120 nF at W.C35 for the U15 switch only. It is upstream of R39.
    switch_ms = (CAP + 0.12) * RAIL / (362 - BASE)
    assert switch_ms < 3 and (220 + 0.12) * RAIL / (362 - BASE) > 3
    assert (456 - BASE) * 3 > charge and (362 - BASE) * 3 > charge
    assert BASE + CAP * 5.25 / FILTER < TRIP
    # Current, load, voltage, cap, residual voltage fraction, gap and RC corners.
    cases = list(
        product(
            (362, 456),
            (25.03, BASE),
            (4.75, 5.026, RAIL),
            (80, 100, incoming, CAP),
            (0, 0.25, 0.5, 0.75, 0.95),
            (5, 10, 15, 20, 30, 40, 50),
            (FILTER, 37.16),
        )
    )
    values = [cycles(*case) for case in cases]
    assert len(cases) == 3360
    assert max(v[0] for v in values) < 3 and max(v[1] for v in values) < TRIP
    by_gap = {}
    for gap in sorted({c[5] for c in cases}):
        subset = [v[2] for c, v in zip(cases, values, strict=True) if c[5] == gap]
        by_gap[str(gap)] = dict(
            peak_mA=round(max(subset), 4), at_or_above_172=sum(x >= TRIP for x in subset)
        )
    assert by_gap["30"]["peak_mA"] < TRIP and by_gap["10"]["peak_mA"] > TRIP
    return dict(
        scope="Conditional model only. Hold for captures and independent review.",
        direct_max_catalogue_uF=round(incoming, 3),
        remaining_to_125_uF=round(CAP - incoming, 3),
        direct_charge_uC=charge,
        stress_pulse_excess_uC=round((456 - BASE) * 3, 3),
        switch_charge_ms=round(switch_ms, 6),
        switch_margin_us=round(1000 * (3 - switch_ms), 3),
        max_interval_excess_at_172_uC=round((TRIP - BASE) * FILTER, 4),
        bounded_forward_peak_mA=round(BASE + charge / FILTER, 4),
        stress_cases=len(cases),
        single_peak_mA=round(max(v[1] for v in values), 4),
        imposed_discharge_by_gap_ms=by_gap,
    )


def require(ok, message):
    if not ok:
        raise ValueError(message)


def review(samples, mA, volts, clock_ppm):
    """Screen a settled-monitor startup or restart record, never a release decision."""
    require(
        all(math.isfinite(x) and x > 0 for x in (mA, volts, clock_ppm)) and clock_ppm < 1e6,
        "Use positive, finite absolute errors and a fractional clock error below unity",
    )
    scale = clock_ppm / 1e6
    previous = settled = None
    start = last_current = rail = 0.0
    startup_charge = 0.0
    first_rise = False
    running = excess = 0.0
    minimum_gap = math.inf
    reverse_low = reverse_high = 0.0
    minimum_current = math.inf
    peak_current = 0.0
    for line, row in enumerate(samples, 2):
        require(len(row) == len(FIELDS) and all(map(math.isfinite, row)), f"Invalid sample on line {line}")
        t, current, rail, avg, trip = row
        require(
            -0.10 <= rail - volts and rail + volts <= 5.25,
            f"Insert rail outside capture screen on line {line}",
        )
        require(
            -0.10 <= avg - volts and 1.42 <= trip - volts and trip + volts <= 1.47,
            f"Invalid filter or unsettled reference on line {line}",
        )
        minimum_gap = min(minimum_gap, trip - avg - 2 * volts)
        minimum_current = min(minimum_current, current)
        peak_current = max(peak_current, current + mA)
        if previous is None:
            require(
                rail + volts <= 0.20 and avg + volts <= 0.10,
                "Begin with a discharged insert and filter and a settled reference",
            )
            start = t
        else:
            dt = t - previous
            require(0 < dt <= 0.010000001, f"Time must increase with gaps at most 10 µs on line {line}")
            # Upper rectangular envelope of clipped positive current. Signed deficits
            # can only consume earlier surplus. Never bank idle time as credit.
            upper = max(0, last_current, current) + mA
            # Enclose only upstream charge. Opposite-sign samples may straddle zero.
            reverse_high += max(0, mA - min(current, last_current)) * dt * (1 + scale)
            reverse_low += max(0, -mA - max(current, last_current)) * dt * (1 - scale)
            if not first_rise:
                startup_charge += upper * dt * (1 + scale)
            delta = upper - BASE
            running = max(0, running + delta * dt * (1 + scale if delta > 0 else 1 - scale))
            excess = max(excess, running)
        if rail - volts < 4.75:
            settled = None
        elif settled is None:
            first_rise = True
            settled = t
        previous, last_current = t, current
    reverse_peak = max(0, mA - minimum_current)
    require(previous is not None and (previous - start) * (1 - scale) >= 190, "Incomplete trace")
    require(
        settled is not None and (previous - settled) * (1 - scale) >= 5 * 37.16,
        "Keep at least five long time constants after final recovery",
    )
    require(
        all(
            math.isfinite(x)
            for x in (excess, startup_charge, minimum_gap, reverse_high, reverse_peak, peak_current)
        ),
        "Unbounded capture",
    )
    flags = []
    if startup_charge < 80 * (4.75 - 0.20):
        flags.append(
            "Insufficient recorded charge even for a nominal 80 µF C500. Check probe and backfeed."
        )
    if peak_current > 456:
        flags.append("Peak R39 current beyond the steady clamp model. Review overshoot and C35 current.")
    if minimum_current < -mA:
        flags.append("Reverse current detected. Review backfeed and monitor recovery.")
    if excess > CAP * RAIL:
        flags.append("Excess charge outside the 5.17 V direct-capacitor budget.")
    if BASE + excess / FILTER >= TRIP:
        flags.append("Cannot exclude a filter trip from the charge bound.")
    if minimum_gap <= 0.012:
        flags.append("Comparator headroom at or below 12 mV.")
    return dict(
        status="HOLD for investigation" if flags else "Within trace screen only. Engineering hold remains.",
        peak_forward_mA=peak_current,
        peak_reverse_upper_mA=reverse_peak,
        reverse_lower_uC=reverse_low,
        reverse_upper_uC=reverse_high,
        excess_uC=excess,
        conditional_RC_upper_mA=BASE + excess / FILTER,
        min_comparator_gap_mV=1000 * minimum_gap,
        flags=flags,
    )


def capture(path, mA, volts, ppm):
    with path.open(encoding="utf-8-sig", newline="") as f:
        data = csv.reader(f)
        require(next(data, None) == FIELDS, "Expected " + ",".join(FIELDS))
        return review((tuple(map(float, line)) for line in data), mA, volts, ppm)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--error-mA", type=float)
    parser.add_argument("--error-V", type=float)
    parser.add_argument("--clock-ppm", type=float)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    errors = (args.error_mA, args.error_V, args.clock_ppm)
    if args.capture is None:
        if any(x is not None for x in errors):
            parser.error("Supply a CSV capture with uncertainties")
        print(json.dumps(study(), indent=2))
    else:
        if None in errors:
            parser.error("Provide all three uncertainty bounds")
        try:
            result = capture(args.capture, *errors)
        except (ValueError, OSError, csv.Error) as error:
            parser.error(str(error))
        print(json.dumps(result, indent=2))
        if result["flags"]:
            raise SystemExit(1)
