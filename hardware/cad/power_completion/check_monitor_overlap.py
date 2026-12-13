"""Measure projected proximity of the two 5 V monitor traces in the upper arm.

Usage: python check_monitor_overlap.py BOARD_DIRECTORY
Requires KiCad 10 pcbnew and Shapely 2. Distances are in XY, excluding the
dielectric separation. This measures geometry only and cannot predict noise.
"""

import hashlib
import json
import sys
from pathlib import Path

import pcbnew as pcb
from shapely import LineString, box, union_all


def measure(directory):
    path = directory / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path.resolve()))
    window = box(25, 30, 210, 40)

    def centerline(net, layer):
        segments = []
        for track in board.GetTracks():
            if (track.GetNetname() != '/M_rail_monitor/' + net or
                    isinstance(track, pcb.PCB_VIA) or track.GetLayer() != layer):
                continue
            points = [(p.x / 1e6, p.y / 1e6) for p in (track.GetStart(), track.GetEnd())]
            line = LineString(points).intersection(window)
            if line.length:
                if track.GetWidth() != 200000:
                    raise ValueError(f'Unexpected width on {net}')
                segments.append(line)
        if not segments:
            raise ValueError(f'Missing upper-arm trace on {net}')
        return union_all(segments)

    inner2 = centerline('5V_DIG_UV_OK', pcb.In2_Cu)
    inner3 = centerline('V5_REG_OV_OK', pcb.In3_Cu)
    lengths = {}
    for radius in (0, 0.20, 0.40, 0.60, 0.80):
        band = inner2.buffer(radius, quad_segs=64) if radius else inner2
        lengths[f'{radius:.2f}'] = round(inner3.intersection(band).length, 4)
    return {
        'board_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'xy_window_mm': window.bounds,
        'trace_width_mm': 0.20,
        'In2_5V_DIG_UV_OK_mm': round(inner2.length, 4),
        'In3_V5_REG_OV_OK_mm': round(inner3.length, 4),
        'In3_length_mm_by_max_XY_distance_to_In2_centerline_mm': lengths,
    }


if __name__ == '__main__':
    print(json.dumps(measure(Path(sys.argv[1])), indent=2))
