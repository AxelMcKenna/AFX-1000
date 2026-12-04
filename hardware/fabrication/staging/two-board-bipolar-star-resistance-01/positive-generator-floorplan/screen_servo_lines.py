"""Screen the independent-sense and shared-trace layouts of the 19 V SET servo."""

import argparse
import itertools
import json
from pathlib import Path

import numpy as np


FREQUENCY = np.logspace(-2, 9, 441)
S = 2j * np.pi * FREQUENCY


def line_admittance(length, velocity, impedance, width):
    # Copper and dielectric allocations for an as-yet unrouted carrier connection.
    resistance_per_m = 0.01724 * (1 + 0.00393 * (85 - 20)) / (0.070 * width)
    series = resistance_per_m + S * impedance / velocity
    shunt = S / (velocity * impedance)
    propagation = np.sqrt(series * shunt) * length
    characteristic = np.sqrt(series / shunt)
    return 1 / (characteristic * np.tanh(propagation)), -1 / (characteristic * np.sinh(propagation))


def responses(
    length, velocity, impedance, width, drive_ohms, isolate_at_amplifier,
    rfactor, cset, cfactor, sense_spur_m=None, feedback_top_ohms=660000, local_set_m=0.005,
):
    # O is the op-amp output pin, D1/D2 are the drive trace ends, S is the
    # regulator SET land, X is the remote divider input and F is the inverting input.
    # The resistor may be at either end of the drive trace. The compensation
    # capacitor always stays local between O and F.
    O, D1, D2, SET, X, F = range(6)
    y = np.zeros((len(S), 6, 6), complex)
    current = np.zeros((len(S), 6, 1), complex)

    def element(a, b, admittance):
        y[:, a, a] += admittance
        if b is not None:
            y[:, b, b] += admittance
            y[:, a, b] -= admittance
            y[:, b, a] -= admittance

    def line(a, b, span):
        diagonal, mutual = line_admittance(span, velocity, impedance, width)
        y[:, a, a] += diagonal
        y[:, b, b] += diagonal
        y[:, a, b] += mutual
        y[:, b, a] += mutual

    element(O, None, 1 / drive_ohms)
    current[:, O, 0] = 1 / drive_ohms
    # Include the actual fan-out on the resistor's short side as well.
    first_span = 0.025 if isolate_at_amplifier else length - local_set_m
    line(O, D1, first_span)
    element(D1, D2, 1 / (6800 * rfactor))
    line(D2, SET, length - first_span)
    if sense_spur_m is None:
        line(SET, X, length)
    else:
        # On the shared route the divider branches on the amplifier side of
        # the long SET conductor, downstream of the isolation resistor.
        line(D2, X, sense_spur_m)
    element(X, F, 1 / feedback_top_ohms)
    element(F, None, 1 / 100000)
    element(SET, None, S * cset)
    element(O, F, S * 47e-9 * cfactor)
    solved = np.linalg.solve(y, current)
    return solved[:, F, 0], solved[:, SET, 0]


def run(shared_set=False):
    output = []
    lengths = (0.25, 0.30) if shared_set else (0.20, 0.30)
    sense_spurs = (0.004, 0.020) if shared_set else (None,)
    placements = (True,) if shared_set else (False, True)
    for near in placements:
        count = 0
        minimum = 180.0
        peakmax = 0.0
        worst = {}
        for length, velocity, impedance, width, rout, rf, cs, cf, spur in itertools.product(
            lengths,
            (1.5e8, 1.9e8),
            (40.0, 100.0),
            (0.20, 0.40),
            (5.0, 25.0, 50.0),
            (0.99, 1.01),
            (50e-9, 120e-9),
            (0.95, 1.05),
            sense_spurs,
        ):
            beta, transfer = responses(length, velocity, impedance, width, rout, near, rf, cs, cf, spur)
            for a0, gb, pole in itertools.product((1e6, 1e7), (5e6, 15e6), (1.5, 3.0)):
                amp = a0 / ((1 + S / (2 * np.pi * gb / a0)) * (1 + S / (2 * np.pi * gb * pole)))
                loop = amp * beta
                gain = np.abs(loop)
                cross = np.flatnonzero((gain[:-1] >= 1) & (gain[1:] < 1))
                if len(cross) != 1:
                    raise ValueError(f"Unexpected crossover count {len(cross)}")
                j = int(cross[0]) + 1
                pm = 180 + np.angle(loop[j], deg=True)
                peak = float(np.max(np.abs(amp * transfer / (1 + loop))) / 7.6)
                if pm < minimum:
                    minimum = float(pm)
                    worst = dict(
                        length_m=length,
                        velocity_m_s=velocity,
                        impedance_ohm=impedance,
                        width_mm=width,
                        output_resistance_ohm=rout,
                        isolation_resistance_factor=rf,
                        set_capacitance_F=cs,
                        compensation_factor=cf,
                        dc_gain=a0,
                        gbw_Hz=gb,
                        second_pole_multiple=pole,
                        crossover_upper_sample_Hz=FREQUENCY[j],
                    )
                    if spur is not None:
                        worst["sense_spur_m"] = spur
                peakmax = max(peakmax, peak)
                count += 1
        output.append(
            dict(
                resistor_placement="amplifier" if near else "regulator",
                cases=count,
                minimum_phase_margin_deg=minimum,
                maximum_normalized_closed_loop_peak=peakmax,
                worst=worst,
            )
        )
    result = dict(
        length_each_m=list(lengths),
        amplifier_side_lead_m=0.025,
        regulator_side_lead_m=0.005,
        phase_velocity_m_s=[1.5e8, 1.9e8],
        trace_impedance_ohm=[40, 100],
        trace_width_mm=[0.20, 0.40],
        amplifier_output_resistance_ohm=[5, 25, 50],
        copper_um=70,
        temperature_C=85,
        models=output,
        includes_ldo_internal_loop=False,
        includes_mutual_coupling=False,
        uses_manufacturer_amplifier_macromodel=False,
    )


    if shared_set:
        result["drive_length_m"] = result.pop("length_each_m")
        result["sense_spur_m"] = list(sense_spurs)
        result["sense_junction"] = "Amplifier-side end of the shared SET line, after R23"
        result.pop("regulator_side_lead_m")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--shared-set", action="store_true", help="Model the routed common drive and sense conductor")
    a = p.parse_args()
    a.output.write_text(json.dumps(run(a.shared_set), indent=2) + "\n")
