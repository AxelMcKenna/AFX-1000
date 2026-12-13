"""Screen constant-width paths across two local 5 V feed windows.

Usage: python check_feed_corridors.py BOARD_DIRECTORY
This is a layout diagnostic with free Y at both ends. It ignores terminal
access, vias between layers, same-net holes and thermal restrictions. It
reserves the two reference layers and existing other-net copper. A narrow
result does not rule out variable widths, parallel copper or a new placement.
"""

import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import LineString, Point, Polygon, box, get_parts, union_all

# Each test spans the X gap between facing pad extents, with free Y.
TESTS = {
    'PWR_5V_DIG_SRC': ((173, 109, 211, 125.5), 'P_L20.2', 'P_J23.1'),
    'PWR_V5_REG_SRC': ((198, 130, 236, 149), 'P_J24.1', 'P_U22.10'),
}
LAYERS = ('F.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'In5.Cu', 'B.Cu')
GAP = 0.20


def xy(vector):
    return vector.x / 1e6, vector.y / 1e6


def polygons(shapes):
    def chain(line):
        return [xy(p) for p in line.CPoints()]

    for i in range(shapes.OutlineCount()):
        holes = [chain(shapes.CHole(i, j)) for j in range(shapes.HoleCount(i))]
        yield Polygon(chain(shapes.COutline(i)), holes).buffer(0)


def pad_shape(pad):
    shape = pcb.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(shape, pad.GetLayer(), 0, 3000, pcb.ERROR_OUTSIDE)
    return union_all(list(polygons(shape)))


def obstacles(board):
    for pad in board.GetPads():
        yield pad, pad_shape(pad)
    for track in board.GetTracks():
        if isinstance(track, pcb.PCB_VIA):
            yield track, Point(xy(track.GetPosition())).buffer(track.GetWidth(0) / 2e6)
        else:
            if isinstance(track, pcb.PCB_ARC):
                raise ValueError('Recheck arc geometry before applying the line model')
            yield track, LineString([xy(track.GetStart()), xy(track.GetEnd())]).buffer(track.GetWidth() / 2e6)
    for zone in board.Zones():
        if zone.GetIsRuleArea() and zone.GetDoNotAllowTracks():
            for region in polygons(zone.Outline()):
                yield zone, region


def span_width(copper, x1, x2):
    # A line of width w fits only if its center can stay w/2 from all edges.
    low, high = 0, 20
    for _ in range(12):
        width = (low + high) / 2
        parts = get_parts(copper.buffer(-width / 2))
        if any(p.bounds[0] <= x1 and p.bounds[2] >= x2 for p in parts):
            low = width
        else:
            high = width
    return round(low, 3)


def measure(directory):
    path = directory / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path.resolve()))
    regions = list(obstacles(board))
    results = {}
    for net, (bounds, left, right) in TESTS.items():
        window = box(*bounds)
        margin = window.buffer(GAP)
        nearby = [(item, shape) for item, shape in regions
                  if item.GetNetname() != net and shape.intersects(margin)]
        ends = []
        for label, index in [(left, 2), (right, 0)]:
            ref, pin = label.split('.')
            terminal = board.FindFootprintByReference(ref).FindPadByNumber(pin)
            if not terminal or terminal.GetNetname() != net:
                raise ValueError(f'Unexpected pad assignment at {label}')
            ends.append(pad_shape(terminal).bounds[index])
        widths = {}
        for layer in LAYERS:
            layer_id = board.GetLayerID(layer)
            blocked = [shape for item, shape in nearby if item.IsOnLayer(layer_id)]
            for zone in board.Zones():
                if zone.IsOnLayer(layer_id) and not zone.GetIsRuleArea() and zone.GetNetname() != net:
                    blocked.extend(p.intersection(margin) for p in polygons(zone.GetFilledPolysList(layer_id))
                                   if p.intersects(margin))
            free = window.difference(union_all(blocked).buffer(GAP))
            widths[layer] = span_width(free, *ends)
        results[net] = {'window_mm': bounds, 'terminals': [left, right], 'x_span_mm': ends,
                        'estimated_max_uniform_width_mm': widths}
    return {'board_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'obstacle_margin_mm': GAP, 'feeds': results}


if __name__ == '__main__':
    print(json.dumps(measure(Path(sys.argv[1])), indent=2))
