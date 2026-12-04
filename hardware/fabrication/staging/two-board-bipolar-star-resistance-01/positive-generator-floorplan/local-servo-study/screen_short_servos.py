"""Screen the original +19 V and +12 V active SET loops at shorter physical spans."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from screen_servo_lines import FREQUENCY, S, responses


def sweep(top_ohms, length):
    worst = {}
    minimum = 180.0
    maximum_peak = 0.0
    count = 0
    corners = itertools.product(
        (1.5e8, 1.9e8), (40, 100), (5, 25, 50), (0.99, 1.01),
        (50e-9, 120e-9), (0.95, 1.05), (0.003, 0.010),
    )
    for velocity, impedance, output_ohms, rfactor, cset, cfactor, local in corners:
        beta, transfer = responses(
            length, velocity, impedance, 0.25, output_ohms, False, rfactor, cset, cfactor,
            feedback_top_ohms=top_ohms, local_set_m=local,
        )
        for gain, gbw, pole in itertools.product((1e6, 1e7), (5e6, 15e6), (1.5, 3.0)):
            amplifier = gain / ((1 + S / (2 * np.pi * gbw / gain)) * (1 + S / (2 * np.pi * gbw * pole)))
            loop_gain = amplifier * beta
            amplitude = np.abs(loop_gain)
            crossings = np.flatnonzero((amplitude[:-1] >= 1) & (amplitude[1:] < 1))
            if len(crossings) != 1:
                raise ValueError(f"Expected one unity crossing, found {len(crossings)}")
            i = int(crossings[0])
            frac = -np.log(amplitude[i]) / np.log(amplitude[i + 1] / amplitude[i])
            phase = np.unwrap(np.angle(loop_gain)) * 180 / np.pi
            margin = 180 + phase[i] + frac * (phase[i + 1] - phase[i])
            closed = np.abs(amplifier * transfer / (1 + loop_gain))
            maximum_peak = max(maximum_peak, float(np.max(closed)) / (1 + top_ohms / 100000))
            count += 1
            if margin < minimum:
                minimum = float(margin)
                worst = dict(velocity_mps=velocity, impedance_ohm=impedance,
                             amplifier_drive_ohm=output_ohms, r23_ratio=rfactor,
                             set_cap_F=cset, ccomp_ratio=cfactor, local_drive_after_resistor_mm=1000*local,
                             a0=gain, gbw_Hz=gbw, higher_pole_ratio=pole,
                             unity_cross_Hz=float(FREQUENCY[i]*(FREQUENCY[i+1]/FREQUENCY[i])**frac))
    return dict(force_and_independent_sense_length_mm=1000*length, minimum_phase_margin_deg=minimum,
                maximum_normalized_closed_loop_gain=maximum_peak, corners=count, worst=worst)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    dest = cli.parse_args().output
    rails = {rail: [sweep(top, length) for length in (0.025, 0.040, 0.060)]
             for rail, top in (("P19", 660000), ("P12", 380000))}
    basis = Path(__file__).resolve().parents[1] / "screen_servo_lines.py"
    report = dict(model="Unchanged two-pole amplifier and distributed traces. Local isolation resistor and independent sense conductor; actual device models, coupling and measured behavior remain open.",
                  source_script_sha256=hashlib.sha256(basis.read_bytes()).hexdigest(), rails=rails)
    dest.write_text(json.dumps(report, indent=2) + "\n")
