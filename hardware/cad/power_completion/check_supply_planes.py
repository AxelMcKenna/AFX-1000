"""Screen saved supply fills between existing vias using KiCad 10 and Shapely.

Usage: python check_supply_planes.py PARENT_DIRECTORY CANDIDATE_DIRECTORY
Only filled-zone geometry is measured. The erosion test does not predict
voltage drop, impedance, temperature or the current capacity of a plane.
"""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Point, Polygon, union_all

INPUT = ('PWR_DC_IN', (281.2, 21.5), (187.0, 114.8))
TESTS = {
    'In2.Cu': INPUT,
    'In3.Cu': INPUT,
    'In4.Cu': ('PWR_5V_DIG_SRC', (133.524, 122.55), (132.25, 123.65)),
}


def fill(board, net, layer):
    def points(line):
        return [(p.x / 1e6, p.y / 1e6) for p in line.CPoints()]

    parts = []
    for zone in board.Zones():
        if zone.GetNetname() != net or zone.GetIsRuleArea() or not zone.IsOnLayer(layer):
            continue
        polygons = zone.GetFilledPolysList(layer)
        for i in range(polygons.OutlineCount()):
            holes = [points(polygons.CHole(i, h)) for h in range(polygons.HoleCount(i))]
            parts.append(Polygon(points(polygons.COutline(i)), holes).buffer(0))
    if not parts:
        raise ValueError(f'Missing {net} fill on layer {layer}')
    return union_all(parts)


def measure(directory):
    path = directory / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path.resolve()))
    vias = {(t.GetNetname(), (t.GetPosition().x / 1e6, t.GetPosition().y / 1e6))
            for t in board.GetTracks() if isinstance(t, pcb.PCB_VIA)}
    results = {}
    for layer, (net, a, b) in TESTS.items():
        if not all((net, xy) in vias for xy in (a, b)):
            raise ValueError(f'Expected via pair absent on {net}')
        copper = fill(board, net, board.GetLayerID(layer))
        checks = {}
        for inset in (0, 0.10, 0.20, 0.25, 0.30, 0.40):
            region = copper.buffer(-inset) if inset else copper
            checks[f'{inset:.2f}'] = any(
                poly.covers(Point(a)) and poly.covers(Point(b))
                for poly in getattr(region, 'geoms', [region])
            )
        results[layer] = {'net': net, 'from_mm': a, 'to_mm': b,
                          'total_fill_mm2': round(copper.area, 4), 'connected_at_inset_mm': checks}
    return {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'layers': results}


if __name__ == '__main__':
    parent, candidate = (measure(Path(d)) for d in sys.argv[1:])
    print(json.dumps({'parent': parent, 'candidate': candidate}, indent=2))
    if not all(r['connected_at_inset_mm']['0.00'] for r in candidate['layers'].values()):
        raise SystemExit(1)
