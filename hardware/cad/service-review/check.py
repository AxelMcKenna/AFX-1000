"""Verify the two service revisions against their saved KiCad parents.

Run with KiCad 10 Python and Shapely 2. All coordinates and gaps are mm.
Ground proximity and projections are geometry screens only.
"""
from collections import defaultdict
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import re
import sys

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'power_completion'))
from check_feed_corridors import xy, pad_shape, polygons
from check_kelvin import inspect
from check_supply_planes import fill
from check_supply_revision import require
from verify_routing import uid, placements, tracks, pad_groups


def silk(board, edits, profile):
    """Compare actual KiCad text strokes to exposed pads, holes and courtyards."""
    objects = {uid(o):o for o in board.GetDrawings()}
    labels = edits['labels']
    refs = {f.GetReference() for f in board.GetFootprints()
            if re.fullmatch(r'.*_(J|TP|S|F)\d+', f.GetReference())}
    require(set(labels) == refs | {'title'}, 'Incomplete service labels')
    holes = [sh.Point(xy(v.GetPosition())).buffer(v.GetDrillValue()/2e6)
             for v in board.GetTracks() if isinstance(v, pcb.PCB_VIA)]
    result = {}
    for side, layer, mask, court in [('F', pcb.F_SilkS, pcb.F_Mask, pcb.F_CrtYd),
                                     ('B', pcb.B_SilkS, pcb.B_Mask, pcb.B_CrtYd)]:
        keep = [pad_shape(p) for p in board.GetPads() if p.IsOnLayer(mask) or p.GetDrillSize().x]
        keep += [p for f in board.GetFootprints() for p in polygons(f.GetCourtyard(court))]
        tree = sh.STRtree(keep + holes)
        marks = []
        for ref, row in labels.items():
            if row['side'] != side:
                continue
            obj = objects[row['uuid']]
            require(obj.GetText() == row['text'] and obj.GetLayer() == layer and
                    obj.IsMirrored() == (side == 'B'), ref)
            require(obj.GetTextHeight() >= 800000 and obj.GetTextThickness() >= 150000, ref)
            poly = pcb.SHAPE_POLY_SET()
            obj.TransformShapeToPolygon(poly, layer, 0, 3000, pcb.ERROR_OUTSIDE)
            shape = sh.union_all(list(polygons(poly)))
            require(not shape.is_empty and profile.contains(shape), ref)
            edge = shape.distance(profile.boundary)
            gap = shape.distance(tree.geometries[tree.nearest(shape)])
            require(edge >= .5 and gap >= .15, f'{ref} edge {edge} gap {gap}')
            marks.append(shape)
            result[ref] = dict(edge=round(edge, 5), obstruction=round(gap, 5))
        require(all(a.distance(b) >= .15 for i,a in enumerate(marks) for b in marks[:i]),
                'Legend separation')
    return result


def domains(board):
    """Enforce the separate controller and host references on both ISO7721s."""
    def pins(r):
        fp = board.FindFootprintByReference(r)
        return fp.GetValue(), {p.GetNumber():p.GetNetname() for p in fp.Pads()}

    out = {}
    for rail, iso, local, host in [('N19','N_U19','N_C13','N_C39'), ('N12','N_U24','N_C40','N_C55')]:
        value, pin = pins(iso)
        require(value == 'ISO7721FDR', iso)
        expected = {'1':'/N_negative_startup_protection/'+rail+'_INTVCC',
                    '4':'PWR_'+rail+'_SOURCE', '5':'PWR_AGND', '8':'PWR_NF_RAW5'}
        require(all(pin[k] == n for k,n in expected.items()), iso)
        for cap, pos, neg in [(local, '1','4'), (host,'8','5')]:
            val, nodes = pins(cap)
            require(val.startswith('100nF') and nodes == {'1':pin[pos], '2':pin[neg]}, cap)
        out[iso] = dict(pins=expected, controller_bypass=local, host_bypass=host)
    return out


def serial(board, additions):
    layers = list(board.GetEnabledLayers().CuStack())
    planes = {i:fill(board, 'LINK_AGND', layers[i]) for i in (1,4,6)}
    ref = {0:planes[1], 2:planes[1], 3:planes[4], 5:planes[4].union(planes[6]), 7:planes[6]}
    for g in planes.values():
        sh.prepare(g)
    for q in additions.values():
        require(all(g.covers(sh.Point(q)) for g in planes.values()), f'No plane contact at {q}')
    stitches = [xy(t.GetPosition()) for t in board.GetTracks()
                if isinstance(t, pcb.PCB_VIA) and t.GetNetname() == 'LINK_AGND']
    stitches += [xy(p.GetPosition()) for p in board.GetPads()
                 if p.GetDrillSize().x and p.GetNetname() == 'LINK_AGND']
    report = defaultdict(lambda:dict(planar_mm=0., outside_projection_mm=0., transitions=[]))
    for t in board.GetTracks():
        net = t.GetNetname()
        if not re.search(r'SDMMC_|MCLK|DAC_DATA_SRC|LINK_(BCLK|WS|ADC_DATA|DAC_DATA|SCL|SDA)$', net):
            continue
        row = report[net]
        if isinstance(t, pcb.PCB_VIA):
            q = xy(t.GetPosition())
            row['transitions'].append([q, round(min(dist(q,p) for p in stitches), 5)])
        else:
            line = sh.LineString([xy(t.GetStart()),xy(t.GetEnd())])
            row['planar_mm'] += line.length
            row['outside_projection_mm'] += line.difference(ref[layers.index(t.GetLayer())]).length
    for row in report.values():
        row['transitions'].sort()
        for key in ('planar_mm','outside_projection_mm'):
            row[key] = round(row[key],5)
    return report


def run(name):
    signal = name == 'signal'
    base = HERE.parent/('signal_completion/codec-support-01' if signal else 'power_completion/kelvin-01')
    folder = HERE/name
    source, = base.glob('*.kicad_pcb')
    target = folder/source.name
    for p in base.rglob('*'):
        if p.suffix in ('.kicad_sch','.kicad_dru','.kicad_pro','.kicad_mod','.kicad_sym') or p.name.endswith('-lib-table'):
            require(p.read_bytes() == (folder/p.relative_to(base)).read_bytes(), str(p))
    edits = json.loads((folder/'edits.json').read_text())
    old, board = [pcb.LoadBoard(str(p)) for p in (source, target)]
    require(placements(old) == placements(board), 'Placement changes')
    pads, groups = pad_groups(board)
    require((pads, groups) == pad_groups(old), 'Connectivity changes')
    a, b = tracks(old), tracks(board)
    additions = edits['stitches']
    require(len(additions) == (4 if signal else 0) and set(b)-set(a) == set(additions), 'Via inventory')
    require(all(b[k] == a[k] for k in a), 'Existing copper modified')
    for k,q in additions.items():
        net, pos, _, _, width, hole = b[k]
        require(net == 'LINK_AGND' and (width,hole) == (600000,300000)
                and tuple(round(x*1e6) for x in q) == pos, 'Unexpected stitch')
    profile = sh.Polygon(json.loads((base.parent.parent/'power_completion/kelvin-01/pair.json').read_text())[name]['profile_mm'])
    result = dict(board_sha256=sha256(target.read_bytes()).hexdigest(),
                  parent_sha256=sha256(source.read_bytes()).hexdigest(),
                  footprints=len(placements(board)), assigned_pads=len(pads),
                  groups=len(set(groups.values())), retained=len(a), stitches=len(additions),
                  label_clearance_mm=silk(board, edits, profile))
    if signal:
        before, now = serial(old, {}), serial(board, additions)
        for n, r in before.items():
            require(now[n]['planar_mm'] == r['planar_mm'] and
                    now[n]['outside_projection_mm'] <= r['outside_projection_mm']+.00001, n)
        result.update(before=before, after=now)
        for n,l in [('D__5V_DIG',pcb.In2_Cu),('D__5V_DIG',pcb.B_Cu)]:
            delta = fill(board,n,l).symmetric_difference(fill(old,n,l)).area
            require(delta < .00001, f'Supply pour changed {delta}')
    else:
        result.update(iso7721=domains(board), kelvin=inspect(board))
    return result


if __name__ == '__main__':
    print(json.dumps(run(sys.argv[1]), sort_keys=True, indent=2))
