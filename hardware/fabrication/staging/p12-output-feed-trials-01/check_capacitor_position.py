"""Evaluate front-body clearance for E_C12 against revision 638's measured envelopes."""

import argparse
import hashlib
import json
import math
from pathlib import Path


def overlaps_vertical(span, other):
    return max(span[0], other[0]) < min(span[1], other[1])


def measure(capture_path):
    source = capture_path.read_bytes()
    capture = json.loads(source)
    items = capture["component_envelopes"] + capture["rear_body_envelopes"] + capture["tail_envelopes"]
    items += [(row["id"], row["xy"], row["z"]) for row in capture["context"] if "xy" in row and "z" in row]
    _, bounds, z_range = next(row for row in capture["component_envelopes"] if row[0] == "E_C12")
    half_x, half_y = (bounds[2] - bounds[0]) / 2, (bounds[3] - bounds[1]) / 2
    origin = [(bounds[0] + bounds[2]) / 2, (bounds[1] + bounds[3]) / 2]
    terminal = [65.62, 155.5]  # E_J3 pin 4 on revision 638.
    clearance = 0.2
    pitch = 0.22
    window = [37, 128, 95, 180]
    nearby = []
    for name, (x1, y1, x2, y2), z in items:
        if name == "E_C12" or not overlaps_vertical(z_range, z):
            continue
        if x2 + half_x + clearance < window[0] or x1 - half_x - clearance > window[2]:
            continue
        if y2 + half_y + clearance < window[1] or y1 - half_y - clearance > window[3]:
            continue
        nearby.append((x1 - half_x, y1 - half_y, x2 + half_x, y2 + half_y))
    tested = clear = 0
    best = None
    for ix in range(math.ceil((window[2] - window[0]) / pitch)):
        x = window[0] + ix * pitch
        for iy in range(math.ceil((window[3] - window[1]) / pitch)):
            y = window[1] + iy * pitch
            tested += 1
            if any(math.hypot(max(left - x, x - right, 0), max(bottom - y, y - top, 0)) < clearance - 1e-9
                   for left, bottom, right, top in nearby):
                continue
            clear += 1
            probe = (math.dist((x, y), terminal), x, y)
            if best is None or probe < best:
                best = probe
    return {
        "capture_sha256": hashlib.sha256(source).hexdigest(),
        "window_mm": window,
        "grid_pitch_mm": pitch,
        "minimum_body_clearance_mm": clearance,
        "body_envelope_xy_size_mm": [2 * half_x, 2 * half_y],
        "body_z_mm": z_range,
        "header_pin4_mm": terminal,
        "current_center_mm": origin,
        "current_center_to_header_mm": math.dist(origin, terminal),
        "tested_centers": tested,
        "clear_centers": clear,
        "nearest_clear_center_mm": list(best[1:]) if best else None,
        "nearest_center_to_header_mm": best[0] if best else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    print(json.dumps(measure(args.capture), indent=2))
