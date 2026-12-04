"""Recalculate both positive regulator loop screens using the archived routed lengths."""
import argparse
import importlib.util
import itertools
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[5] / "screen_servo_lines.py"
SPEC = importlib.util.spec_from_file_location("positive_servo_lines", SOURCE)
MODEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODEL)
S = MODEL.S
FREQUENCY = MODEL.FREQUENCY

COMMON = [
    ("output", "force_start", "force"),
    ("force_end", "set", "after_resistor"),
    ("output", "comp_plus", "comp_out"),
    ("feedback", "comp_minus", "comp_fb"),
    ("mid_start", "mid_end", "mid"),
    ("lower_ground", None, "kelvin"),
]
RAILS = {
    "P19": [
        ("set", "set_via", "to_tap"),
        ("set_via", "top_input", "sense"),
        ("set_via", "set_cap", "setcap"),
        ("top_end", "bottom_input", "hi_to_lower"),
        ("bottom_input", "comp_minus", "lower_to_comp"),
    ],
    "P12": [
        ("set", "top_input", "sense"),
        ("set", "set_cap", "setcap"),
        ("top_end", "divider_via", "hi_to_via"),
        ("comp_minus", "divider_via", "comp_to_via"),
        ("bottom_input", "divider_via", "lower_to_via"),
    ],
}


def response(rail, paths, velocity, impedance, drive, resistor, set_cap, comp_factor):
    connections = COMMON + RAILS[rail]
    node_names = sorted({name for a, b, _ in connections for name in (a, b) if name is not None})
    node = {name: i for i, name in enumerate(node_names)}
    count = len(node)
    matrix = np.zeros((len(S), count, count), complex)
    current = np.zeros((len(S), count, 1), complex)

    def component(a, b, diagonal, mutual):
        i = node[a]
        matrix[:, i, i] += diagonal
        if b is not None:
            j = node[b]
            matrix[:, j, j] += diagonal
            matrix[:, i, j] += mutual
            matrix[:, j, i] += mutual

    def element(a, b, admittance):
        component(a, b, admittance, -admittance)

    for a, b, name in connections:
        diagonal, mutual = MODEL.line_admittance(
            paths[name]["total_mm"] / 1000, velocity, impedance, 0.25
        )
        component(a, b, diagonal, mutual)
    element("output", None, 1 / drive)
    current[:, node["output"], 0] = 1 / drive
    element("force_start", "force_end", 1 / (6800 * resistor))
    upper = (330000, 330000) if rail == "P19" else (200000, 180000)
    element("top_input", "mid_start", 1 / upper[0])
    element("mid_end", "top_end", 1 / upper[1])
    element("bottom_input", "lower_ground", 1 / 100000)
    element("set_cap", None, S * set_cap)
    element("comp_plus", "comp_minus", S * 47e-9 * comp_factor)
    voltage = np.linalg.solve(matrix, current)
    return voltage[:, node["feedback"], 0], voltage[:, node["set"], 0]


def screen(rail, paths):
    minimum = 180.0
    maximum = 0.0
    count = 0
    passive_corners = itertools.product(
        (1.5e8, 1.9e8), (40, 100), (5, 25, 50), (.99, 1.01), (50e-9, 120e-9), (.95, 1.05)
    )
    for parameters in passive_corners:
        feedback, transfer = response(rail, paths, *parameters)
        for gain, bandwidth, second_pole in itertools.product((1e6, 1e7), (5e6, 15e6), (1.5, 3.0)):
            amplifier = gain / (
                (1 + S / (2 * np.pi * bandwidth / gain))
                * (1 + S / (2 * np.pi * bandwidth * second_pole))
            )
            loop = amplifier * feedback
            magnitude = np.abs(loop)
            down = np.flatnonzero((magnitude[:-1] >= 1) & (magnitude[1:] < 1))
            if len(down) != 1:
                raise ValueError(f"{rail} has {len(down)} downward unity-gain crossings")
            i = down[0]
            fraction = -np.log(magnitude[i]) / np.log(magnitude[i + 1] / magnitude[i])
            phase = np.rad2deg(np.unwrap(np.angle(loop)))
            minimum = min(minimum, 180 + phase[i] + fraction * (phase[i + 1] - phase[i]))
            nominal_gain = 7.6 if rail == "P19" else 4.8
            maximum = max(maximum, np.max(np.abs(amplifier * transfer / (1 + loop))) / nominal_gain)
            count += 1
    return {
        "corners": count,
        "minimum_phase_margin_deg": float(minimum),
        "maximum_normalized_closed_loop_gain": float(maximum),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    capture = json.loads((HERE / "feedback-loop-corners.json").read_text())
    results = {rail: screen(rail, paths) for rail, paths in capture["path_lengths"].items()}
    args.output.write_text(json.dumps(results, indent=2) + "\n")
