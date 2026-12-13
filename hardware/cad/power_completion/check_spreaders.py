"""Audit the revision 2 rear ground pours against revision 1 in KiCad 10.

Usage: python check_spreaders.py OLD_FOLDER NEW_FOLDER
Only calculated fill polygons count toward area. Via holes are subtracted.
This does not measure thermal resistance or electrical return impedance.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import Point, box, get_parts, union_all

from check_feed_changes import outlines
from check_feed_corridors import pad_shape, polygons, xy
from check_supply_planes import fill
from check_supply_revision import require
from verify_routing import placements, tracks, uid

GROUND = 'PWR_AGND'
# Ground terminal numbers on the two TPS543620s are not exposed pads.
PADS = {'P_U1': ['11'], 'P_U13': ['11'], 'P_U101': ['25'], 'P_U22': ['11'],
        'P_U20': ['9', '11'], 'P_U23': ['9', '11']}


def compare(parent, candidate):
    paths = [d / 'power_protection.kicad_pcb' for d in (parent, candidate)]
    digests = [sha256(p.read_bytes()).hexdigest() for p in paths]
    old, board = [pcb.LoadBoard(str(p.resolve())) for p in paths]
    require(placements(old) == placements(board), 'Placement change')
    require(tracks(old) == tracks(board), 'Track or via change')
    projected = json.loads((candidate / 'thermal-regions.json').read_text())
    require(projected['board_sha256'] == digests[1], 'Stale projection')
    specs = json.loads((candidate / 'changes.json').read_text())['spreaders']
    require(len(specs) == len(PADS) and {s['reference'] for s in specs.values()} == PADS.keys(),
            'Missing or unexpected spreader')
    before, after = outlines(old), outlines(board)
    require(after.keys() - before.keys() == specs.keys()
            and all(after.get(k) == v for k, v in before.items()), 'Zone change')
    old_fill, new_fill = [fill(b, GROUND, pcb.B_Cu) for b in (old, board)]
    loss = old_fill.difference(new_fill.buffer(.00001)).area
    require(loss < 1e-5, 'Existing ground lost')
    vias = {xy(t.GetPosition()): t.GetDrillValue() / 2e6 for t in board.GetTracks()
            if isinstance(t, pcb.PCB_VIA) and t.GetNetname() == GROUND
            and t.GetViaType() == pcb.VIATYPE_THROUGH}
    zones = {uid(z): z for z in board.Zones()}
    areas = {}
    for key, spec in specs.items():
        ref = spec['reference']
        zone = zones[key]
        require(zone.GetNetname() == GROUND and list(zone.GetLayerSet().Seq()) == [pcb.B_Cu],
                'Expected rear ground')
        contact = box(*projected['projected_regions'][ref]['projection_bounds_mm'])
        fp = board.FindFootprintByReference(ref)
        pads = [p for p in fp.Pads() if p.GetNumber() in PADS[ref] and p.IsOnLayer(pcb.F_Cu)]
        require({p.GetNumber() for p in pads} == set(PADS[ref])
                and all(p.GetNetname() == GROUND for p in pads), f'{ref} pad net')
        source = union_all([pad_shape(p) for p in pads])
        outline = union_all(list(polygons(zone.Outline())))
        require(outline.covers(contact), f'{ref} partial boundary')
        require(old_fill.intersection(outline).area < 1e-6, f'{ref} overlaps prior ground')
        copper = union_all(list(polygons(zone.GetFilledPolysList(pcb.B_Cu))))
        nearby = {pt: Point(pt) for pt in vias if outline.covers(Point(pt))}
        attached = sorted(pt for pt, p in nearby.items() if copper.covers(p))
        require(attached, f'{ref} lacks a via')
        drills = union_all([nearby[pt].buffer(vias[pt], quad_segs=48) for pt in attached])
        anchored = union_all([part for part in get_parts(copper)
                              if any(part.covers(nearby[pt]) for pt in attached)])
        def area(poly):
            return round(poly.intersection(contact).difference(drills).area, 5)
        areas[ref] = dict(name=fp.GetValue(), front_ground_pads=PADS[ref],
                          projected_mm2=round(contact.area, 5), filled_mm2=area(copper),
                          via_connected_mm2=area(anchored), via_centers_mm=attached,
                          nearest_center_to_front_land_mm=round(min(
                              source.distance(nearby[pt]) for pt in attached), 5))
    return dict(parent_sha256=digests[0], board_sha256=digests[1],
                rear_ground_fill_delta_mm2=round(new_fill.area - old_fill.area, 5),
                contact_area_with_via_mm2=round(sum(r['via_connected_mm2']
                                                   for r in areas.values()), 5),
                contacts=areas, thermal_performance_verified=False)


if __name__ == '__main__':
    print(json.dumps(compare(*(Path(p) for p in sys.argv[1:])), indent=2))
