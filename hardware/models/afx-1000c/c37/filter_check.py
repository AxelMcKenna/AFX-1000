"""Independent ideal RC checks for the C37C and C37D behavioural models.

All currents are in mA, voltages in mV, resistances in ohms and times in ms.
No circuit simulator, instrument, input power or firmware is required.
"""

import csv
import itertools
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent
IDLE = 125.03
LIMIT = 456
WIDTH = 3


def repeated(tau, gap):
    """Steady peak for a high pulse followed by the stated time at IDLE."""
    rise = (LIMIT - IDLE) * -math.expm1(-WIDTH / tau)
    return IDLE + rise / -math.expm1(-(WIDTH + gap) / tau)


def pulses(tau, threshold):
    rise = (LIMIT - IDLE) * -math.expm1(-WIDTH / tau)
    assert 0 < rise < threshold - IDLE
    gap = -tau * math.log1p(-rise / (threshold - IDLE)) - WIDTH
    assert repeated(tau, gap + 0.001) < threshold < repeated(tau, gap - 0.001)
    # Cross-check the steady solution by iterating the two step responses.
    for dwell in (20, 30, 40, 50):
        current = IDLE
        for _ in range(100):
            peak = LIMIT + (current - LIMIT) * math.exp(-WIDTH / tau)
            current = IDLE + (peak - IDLE) * math.exp(-dwell / tau)
        assert abs(repeated(tau, dwell) - peak) < 1e-8
    head = LIMIT + (threshold - LIMIT) * math.exp(WIDTH / tau)
    return gap, head


def steps(path, thresholds, taus):
    """Reconstruct the 50 ohm preload, fault load and RC crossing without SPICE."""
    with path.open() as handle:
        rows = list(csv.DictReader(handle))
    errors = []
    corners = set()
    for row in rows:
        source = float(row["source_mV"])
        load = float(row["load_ohm"]) + float(row["loop_mOhm"]) / 1000
        limit, tau = float(row["trip_mA"]), float(row["tau_ms"])
        r = 1 / 3 + 0.190
        start, end = source / (50 + r), source / (load + r)
        assert start < end < 362 and tau in taus
        assert limit in thresholds or limit == 1000
        delay = tau * math.log((end - start) / (end - limit)) if end > limit else math.inf
        observed = float(row["kill_at"]) * 1000
        assert (delay < 150) == (observed > 0) == (float(row["latched"]) > 4)
        if observed:
            errors.append(observed - 510 - delay)
        # Opposite threshold/tau pairings are absent from the transient set.
        # Check all four independently for the same line/load stimulus.
        for trip, rc in itertools.product(thresholds, taus):
            corners.add((source, load, trip, rc))
            at_end = end + (start - end) * math.exp(-150 / rc)
            assert (at_end > trip) == (end > trip)
    assert 0 < min(errors) <= max(errors) < 0.5
    print(
        f"{path.name}   {len(rows)} transients, {len(corners)} independent RC corners, "
        f"{len(errors)} trips, KILL follows ideal crossing by {min(errors):.3f}–{max(errors):.3f} ms"
    )
    return len(rows), len(corners), len(errors)


def check():
    for name, path, thresholds, taus, counts in (
        ("C37C", "window.csv", (196.8, 210), (14.18, 21.93), (144, 24, 72)),
        ("C37D", "c37d-window.csv", (172, 188), (24.67, 37.16), (240, 40, 128)),
    ):
        assert steps(BASE / path, thresholds, taus) == counts
        limits = [pulses(tau, trip) for tau, trip in itertools.product(taus, thresholds)]
        gap = max(pair[0] for pair in limits)
        head = min(pair[1] for pair in limits)
        print(f"{name}   largest critical gap {gap:.3f} ms, lowest critical initial level {head:.3f} mA")
        assert repeated(taus[0], 50) < thresholds[0]
        assert (repeated(taus[0], 30) > thresholds[0]) == (name == "C37D")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for the filter checks")
    check()
