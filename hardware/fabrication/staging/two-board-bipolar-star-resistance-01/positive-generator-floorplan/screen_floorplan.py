"""Screen positive switch locations while preserving the revision 640 interfaces."""
import argparse
import hashlib
import json
from pathlib import Path

import pcbnew
from shapely import Point, Polygon, STRtree, box, union_all
from shapely.affinity import rotate, scale, translate

from hardware.fabrication.capture_partial_board import polygons


SOURCE = Path(__file__).resolve().parents[2] / 'two-board-clamp-input-bypass-640'
BOARD = SOURCE / 'power_protection.kicad_pcb'
CAPTURE = SOURCE / 'capture.json'
PAIR = ('E_Q1', 'E_Q2')
SITES = ((0, 0), (-1.27, 7.8))
GAP = .2  # Additional room around each proposed body for this placement screen.


def shape(item):
    return union_all([Polygon(p['outer'], p['holes']).buffer(0) for p in polygons(item)])


def local(field, origin, offset):
    return translate(rotate(translate(field, -origin[0], -origin[1]), 90, origin=(0, 0)), *offset)


def xy(item):
    pos = item.GetPosition()
    return (pos.x / 1e6, pos.y / 1e6)


def run(preserve_filters, back_switches, thermal, power_first, passive_only=False):
    cap = json.loads(CAPTURE.read_text())
    power = next(b for b in cap['boards'] if b['id'] == 'power')
    area = Polygon(power['outline']).difference(union_all(
        [Point(x, y).buffer(d / 2) for x, y, d in power['holes']]))
    b = pcbnew.LoadBoard(str(BOARD))
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    mounts = {row[0] for row in cap['mounts']}
    env = {n: (box(*bounds), z) for n, bounds, z in cap['component_envelopes']}
    z0, z1 = env['E_Q1'][1]
    layer = pcbnew.F_Cu
    court_layer = pcbnew.F_CrtYd
    if back_switches:
        mirror_z = 2 * power['z'] + power['thickness']
        z0, z1 = mirror_z - z1, mirror_z - z0
        layer = pcbnew.B_Cu
        court_layer = pcbnew.B_CrtYd
    def mounted(g):
        return scale(g, xfact=-1, origin=(0,0)) if back_switches else g
    obstacles = [(n, body) for n, (body, (lo, hi)) in env.items()
                 if n not in PAIR and min(z1, hi) > max(z0, lo)]
    for name, bounds, (lo, hi) in cap['rear_body_envelopes'] + cap['tail_envelopes']:
        if min(z1, hi) > max(z0, lo):
            obstacles.append((name, box(*bounds)))
    for ob in cap['context']:
        if 'xy' in ob and 'z' in ob and min(z1, ob['z'][1]) > max(z0, ob['z'][0]):
            obstacles.append((ob['id'], box(*ob['xy'])))
    courts = [(name, shape(f.GetCourtyard(court_layer))) for name, f in fps.items() if name not in PAIR]
    fixed_entries = [(n, g) for n, g in obstacles + courts if not g.is_empty]
    fixed = STRtree([g for _, g in fixed_entries])
    motion = [local(union_all([env[n][0], shape(fps[n].GetCourtyard(pcbnew.F_CrtYd))]), xy(fps[n]), off)
              for n, off in zip(PAIR, SITES)]
    motion = [mounted(g) for g in motion]
    allowed = area.buffer(-.5)
    exposed = []
    for t in [*b.GetTracks(), *[p for f in fps.values() for p in f.Pads()]]:
        if not t.IsOnLayer(layer):
            continue
        if t.GetClass() == 'PAD' and t.GetParentFootprint().GetReference() in PAIR:
            continue
        native = pcbnew.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(native, layer, 0, 1000, pcbnew.ERROR_OUTSIDE)
        exposed.append((t.GetNetname(), t.m_Uuid.AsString(), shape(native)))
    tree = STRtree([g for _, _, g in exposed])
    banks = []
    for n, off in zip(PAIR, SITES):
        f = fps[n]
        pads = []
        for p in f.Pads():
            if not p.IsOnLayer(pcbnew.F_Cu):
                continue
            native = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(native, pcbnew.F_Cu, 0, 1000, pcbnew.ERROR_OUTSIDE)
            pads.append((p.GetNetname(), p.GetNumber(), mounted(local(shape(native), xy(f), off))))
        banks.append(pads)
    def terminal(ref, pins):
        return union_all([Point(xy(p)) for p in fps[ref].Pads() if p.GetNumber() in pins]).centroid
    points = {'generator': terminal('P_U7', {'1', '2', '3', '9'}),
              'raw_header': terminal('P_J2', {'1'}), 'disconnect_input': terminal('E_J1', {'1'}),
              'load_takeoff': terminal('E_J3', {'1'}), 'monitor': terminal('M_J2', {'1'})}
    immovable = {'P_U7', *mounts}
    if preserve_filters:
        immovable.update(['E_C4', 'E_C8', 'E_C12', 'E_C16'])
        immovable.update(n for n in fps if '_L' in n)
    probes = {n: [] for n in ['generator', 'load_takeoff', 'disconnect_input']}
    for angle in (0, 90, 180, 270):
        rotated = [rotate(g, angle, origin=(0, 0)) for g in motion]
        bounds = [g.bounds for g in rotated]
        pads = [(net, rotate(g, angle, origin=(0, 0))) for group in banks for net, _, g in group]
        drains = [rotate(union_all([g for _, pin, g in group if pin == '3']).centroid,
                         angle, origin=(0, 0)) for group in banks]
        for target, candidates in probes.items():
            pt = points[target]
            for ix in range(-20, 21):
                for iy in range(-20, 21):
                    x, y = round(pt.x) + ix, round(pt.y) + iy
                    bodies = [box(x+l, y+t, x+r, y+b) for l, t, r, b in bounds]
                    if any(not allowed.covers(g) for g in bodies):
                        continue
                    collisions = sorted({fixed_entries[j][0] for g in bodies for j in
                                         fixed.query(g, predicate="dwithin", distance=GAP - 1e-6)})
                    if any(n not in fps or n in immovable or '_J' in n or '_H' in n for n in collisions):
                        continue
                    endpoints = [translate(p, x, y) for p in drains]
                    near = endpoints[1 if target == 'load_takeoff' else 0].distance(pt)
                    score = (len(collisions), near, endpoints[0].distance(points['generator']) + endpoints[1].distance(points['load_takeoff']))
                    candidates.append((score, x, y, angle, endpoints, pads, bodies, collisions))
    result = {}
    for target, candidates in probes.items():
        fits = []
        proposals = []
        if passive_only and target=='load_takeoff':
            passive_sites=[row for row in candidates if all(n.split('_')[-1][:1] in ('R','C') for n in row[-1])]
            ranked=sorted(passive_sites,key=lambda c:(c[0][1],c[0][0],c[0][2],c[1],c[2],c[3]))
        elif power_first and target=='load_takeoff':
            candidates=[row for row in candidates if len(row[-1])<=4]
            ranked=sorted(candidates,key=lambda c:(c[0][1],c[0][0],c[0][2],c[1],c[2],c[3]))
        else:
            ranked=sorted(candidates,key=lambda c:c[:4])
        for score, x, y, angle, drains, pads, bodies, collisions in ranked:
            if proposals and (power_first or score[0] > len(proposals[0]['bodies_to_relocate'])):
                break
            conflicts = set()
            for net, g in pads:
                pad = translate(g, x, y).buffer(.2)
                conflicts.update(exposed[j][1] for j in tree.query(pad, predicate='intersects') if exposed[j][0] != net)
            candidate = dict(q1_center_mm=[x, y], additional_pair_rotation_deg=angle,
                             q2_center_mm=list(translate(rotate(mounted(Point(SITES[1])), angle, origin=(0, 0)), x, y).coords[0]),
                             generator_to_input_drain_mm=points['generator'].distance(drains[0]),
                             output_drain_to_load_takeoff_mm=points['load_takeoff'].distance(drains[1]),
                             bodies_to_relocate=collisions, switch_face_copper_items_within_0p2_mm=sorted(conflicts))
            if not proposals:
                proposals.append(candidate)
            if not conflicts and not collisions:
                fits.append(candidate)
                break
        result[target] = dict(samples_with_zero_fixed_body_conflicts=sum(row[0][0]==0 for row in candidates),
                              nearest_clear_pair=fits, fewest_local_body_conflicts=proposals)
    if result['load_takeoff']['fewest_local_body_conflicts']:
        seed = result['load_takeoff']['fewest_local_body_conflicts'][0]
        angle = seed['additional_pair_rotation_deg']
        offset = seed['q1_center_mm']
        pair_bodies = [translate(rotate(g, angle, origin=(0, 0)), *offset) for g in motion]
        input_land = translate(rotate(union_all([g for _, pin, g in banks[0] if pin == '3']).centroid,
                                      angle, origin=(0, 0)), *offset)
        regulator = ('P_U7', 'P_C35', 'P_C37')
        fixed_parts = [(n, geom, z) for n, (geom, z) in env.items()
                       if n not in (*regulator, *PAIR, *seed['bodies_to_relocate'])]
        fixed_parts += [(n, box(*bounds), z) for n,bounds,z in cap['rear_body_envelopes'] + cap['tail_envelopes']]
        fixed_parts += [(o['id'], box(*o['xy']), o['z']) for o in cap['context'] if 'xy' in o and 'z' in o]
        origin = xy(fps['P_U7'])
        volumes = []
        for n in regulator:
            body, z = env[n]
            objs = [(a,g) for a,g,h in fixed_parts if min(z[1],h[1]) > max(z[0],h[0])]
            face = pcbnew.B_CrtYd if fps[n].IsFlipped() else pcbnew.F_CrtYd
            for name,f in fps.items():
                if name in (*regulator, *PAIR, *seed['bodies_to_relocate']):
                    continue
                court = shape(f.GetCourtyard(face))
                if not court.is_empty:
                    objs.append((name,court))
            objnames = [v[0] for v in objs]
            volumes.append((n,translate(union_all([body,shape(fps[n].GetCourtyard(face))]),-origin[0],-origin[1]),
                            STRtree([v[1] for v in objs]),objnames))
        backside=[]
        for item in [*b.GetTracks(),*[p for f in fps.values() for p in f.Pads()]]:
            if not item.IsOnLayer(pcbnew.B_Cu) or item.GetNetname()=='PWR_P19_SRC':
                continue
            ref=item.GetParentFootprint().GetReference() if item.GetClass()=='PAD' else None
            if ref in (*regulator,*PAIR,*seed['bodies_to_relocate']):
                continue
            bb=item.GetBoundingBox()
            if not (35<bb.GetRight()/1e6 and bb.GetLeft()/1e6<105 and 110<bb.GetBottom()/1e6 and bb.GetTop()/1e6<185):
                continue
            nat=pcbnew.SHAPE_POLY_SET();item.TransformShapeToPolygon(nat,pcbnew.B_Cu,0,1000,pcbnew.ERROR_OUTSIDE)
            backside.append((ref or item.GetClass(),item.GetNetname(),shape(nat)))
        back_index=STRtree([g for _,_,g in backside])
        source_offset = translate(points['generator'],-origin[0],-origin[1])
        options = []
        for rot in (0,90,180,270):
            relative = [(n,rotate(body,rot,origin=(0,0)),tree,names) for n,body,tree,names in volumes]
            terminal_offset = rotate(source_offset,rot,origin=(0,0))
            for ix in range(-10,11):
                for iy in range(-10,11):
                    x,y = round(input_land.x)+ix, round(input_land.y)+iy
                    hits = set()
                    for n,g,tree,names in relative:
                        here = translate(g,x,y)
                        if not allowed.covers(here) or (min(env[n][1][1], z1)>max(env[n][1][0], z0) and any(here.distance(v)<GAP for v in pair_bodies)):
                            hits.add('outside allocation')
                            break
                        hits.update(names[j] for j in tree.query(here,predicate='dwithin',distance=GAP-1e-6))
                    if any(n not in fps or n in immovable or '_J' in n or '_H' in n or (passive_only and n.split('_')[-1][:1] not in ('R','C')) for n in hits):
                        continue
                    electrode = translate(terminal_offset,x,y)
                    reserve=translate(rotate(box(-4,-3,4,3),rot,origin=(0,0)),x,y)
                    overlaps=back_index.query(reserve,predicate='intersects')
                    disrupted=sum(reserve.intersection(backside[j][2]).area for j in overlaps) if thermal else 0.
                    options.append((disrupted,len(hits),electrode.distance(input_land),x,y,rot,sorted(hits)))
        if options:
            disrupted,count,dist,x,y,rot,hits = min(options)
            result['paired_regulator_and_switches_at_load'] = dict(
                q1_center_mm=offset, q2_center_mm=seed['q2_center_mm'], regulator_parts=list(regulator),
                backside_copper_intrusion_sum_mm2=disrupted if thermal else None,
                regulator_center_mm=[x,y], regulator_rotation_deg=rot, input_drain_to_regulator_output_mm=dist,
                output_drain_to_load_takeoff_mm=seed['output_drain_to_load_takeoff_mm'],
                regulator_displacement_mm=Point(origin).distance(Point(x,y)),
                additional_bodies_to_relocate=hits, switch_bodies_to_relocate=seed['bodies_to_relocate'])
    raw = points['generator'].distance(points['load_takeoff'])
    rho = .01724 * (1 + .00393 * (85 - 20))
    return dict(board_sha256=hashlib.sha256(BOARD.read_bytes()).hexdigest(),
                preserve_rail_bulk_and_inductors=preserve_filters,restrict_displaced_parts_to_resistors_and_capacitors=passive_only, switch_mounting_face="B.Cu" if back_switches else "F.Cu",
                switch_body_z_mm=[z0,z1],
                capture_sha256=hashlib.sha256(CAPTURE.read_bytes()).hexdigest(),
                xy_mm={n:list(p.coords[0]) for n,p in points.items()},
                separation_mm={f'{a}_to_{b}':points[a].distance(points[b]) for a,b in
                               [('generator','raw_header'),('raw_header','disconnect_input'),
                                ('disconnect_input','load_takeoff'),('generator','load_takeoff'),('load_takeoff','monitor')]},
                assumptions=dict(copper_um=70, temperature_C=85, sheet_mohm_per_square=rho/.070,
                                 ideal_uniform_width_total_mm=raw*rho/.070, uniform_length_mm=raw,
                                 planar_grid_mm=1, center_window_half_width_mm=20, material_clearance_screen_mm=GAP),
                pair_screen=result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--preserve-filters', action='store_true')
    parser.add_argument('--back-switches', action='store_true')
    parser.add_argument('--thermal-first', action='store_true')
    parser.add_argument('--power-first', action='store_true')
    parser.add_argument('--passive-only',action='store_true',help='Keep existing active-device sites fixed')
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(args.preserve_filters, args.back_switches, args.thermal_first, args.power_first, args.passive_only), indent=2) + '\n')
