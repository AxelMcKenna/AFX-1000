"""Verify S06 and P06 from saved KiCad geometry against the S05 and P05 boards."""
from collections import defaultdict
from hashlib import sha256
import json
from math import degrees, atan2
from pathlib import Path
import runpy
import sys

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'engineering-05'
prior = runpy.run_path(str(HERE.parent/'engineering-03/check.py'))
from check_supply_planes import fill
from check_supply_revision import require
from verify_routing import uid, placements, tracks, pad_groups


def nm(q):
    return tuple(round(x*1e6) for x in q)


def geometry(items, keys, net, layer, widths):
    links = defaultdict(list)
    pieces = []
    for k,wanted in zip(keys,widths,strict=True):
        n,a,b,l,w,d = items[k]
        require((n,l,w,d)==(net,layer,round(wanted*1e6),None) and a!=b, k)
        links[a].append(b)
        links[b].append(a)
        pieces.append(dict(a=[v/1e6 for v in a],b=[v/1e6 for v in b],w=wanted))
    lines = sh.MultiLineString([(items[k][1],items[k][2]) for k in keys])
    angles = []
    for (x,y),ends in links.items():
        if len(ends)!=2:
            continue
        (a,b),(c,d) = ends
        cross = (a-x)*(d-y)-(b-y)*(c-x)
        dot = (a-x)*(c-x)+(b-y)*(d-y)
        angles.append(round(degrees(atan2(abs(cross),dot)),4))
    return pieces,lines,angles,{p for p,q in links.items() if len(q)==1}


def compare(old, board, change):
    original, final = tracks(old), tracks(board)
    current = original.copy()
    layers = list(board.GetEnabledLayers().CuStack())
    log = []
    for row in change:
        net = row['net']
        layer = layers[row['layer']]
        width = round(row['width']*1e6)
        require(max(row['old_widths'])==row['width'], 'Track neck-down')
        src,initial,before,start = geometry(current,row['removed'],net,layer,row['old_widths'])
        for k in row['removed']:
            del current[k]
        for k,(p,q) in row['added'].items():
            require(k not in current, k)
            current[k] = (net,nm(p),nm(q),layer,width,None)
        dst,revised,after,end = geometry(current,row['added'],net,layer,
                                        [row['width']]*len(row['added']))
        special = row.get('junction')
        if special=='M_R79':
            require(net=='/M_rail_monitor/V3V3_IO' and layer==pcb.F_Cu,net)
            pad, = [p for p in board.FindFootprintByReference('M_R79').Pads() if p.GetNetname()==net]
            require(len(start)==4 and len(end)==3 and len(start & end)==2,net)
            require({tuple(pad.GetPosition())}==end-start, 'Branch off pad center')
            require(all(pad.HitTest(pcb.VECTOR2I(*p)) for p in start-end), 'Old branch endpoints')
            require(len(set(tuple(edge['a']) for edge in dst[1:]))==1 and
                    dst[0]['b']==dst[1]['a'] and dst[2]['a'][0]==dst[2]['b'][0], 'Branch shape')
        elif special=='ground':
            require(net=='LINK_AGND' and layer==pcb.In1_Cu and len(start)==4,net)
            require(not dst and len(src)==6 and width==200000, 'Ground spur inventory')
            # Reject removal if the tongue touches any other track, pad or via.
            for n,a,b,l,w,d in current.values():
                if n==net and (l==layer or d is not None):
                    shape = sh.Point(a) if d is not None else sh.LineString([a,b])
                    require(initial.distance(shape)>(width+w)/2, 'Ground spur has a branch')
            from check_feed_corridors import pad_shape
            mm = sh.MultiLineString([(edge['a'],edge['b']) for edge in src])
            for pad in old.GetPads():
                if pad.GetNetname()==net and pad.IsOnLayer(layer):
                    require(mm.distance(pad_shape(pad))>.1, 'Ground spur touches a pad')
            for b in [old,board]:
                plane = fill(b,net,layer)
                hits = [g for g in sh.get_parts(plane) if mm.distance(g)<=.1]
                require(len(hits)==1,'Ground spur bridges distinct regions')
        else:
            require(special is None and start==end and len(end)==2,net)
            require(sh.line_merge(initial).geom_type=='LineString',net)
        if special is None:
            line = sh.line_merge(revised)
            require(line.geom_type=='LineString' and line.is_simple and not line.is_ring,net)
        require(min(before)<90 and min(after,default=180)>=89.99 and revised.length<=initial.length+1,net)
        log.append(dict(net=net,layer=board.GetLayerName(layer),width_mm=row['width'],
                        old_angles=before,new_angles=after,junction=special,
                        before_mm=round(initial.length/1e6,6),after_mm=round(revised.length/1e6,6),
                        before=src,after=dst))
    require(current==final,'Saved copper does not match replay')
    for k,v in original.items():
        if v[-1] is not None:
            require(final[k]==v,'Via modified')
    return dict(operations=log,added=len(final.keys()-original.keys()),
                removed=len(original.keys()-final.keys()),retained=len(original.keys()&final.keys()),
                shortened_mm=round(sum(r['before_mm']-r['after_mm'] for r in log),5))


def serial(old, board, additions):
    before = prior['serial'](old,{})
    after = prior['serial'](board,additions)
    for net, was in before.items():
        now = after[net]
        require(now['planar_mm']<=was['planar_mm'],net)
        require(now['outside_projection_mm'] <= was['outside_projection_mm']+.00001, net)
        for (pos,a),(q,b) in zip(was['transitions'],now['transitions'],strict=True):
            require(pos==q and b<=a, net)
    pours = {}
    for layer in (pcb.F_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.B_Cu):
        a,b = [fill(t,'D__5V_DIG',layer) for t in (old,board)]
        diff = a.symmetric_difference(b).area
        require(len(sh.get_parts(a))==len(sh.get_parts(b)), 'Digital supply island count changed')
        pours[board.GetLayerName(layer)] = diff
    return dict(before=before,after=after,digital_pour_difference_mm2=pours)


def run(name):
    folder, base = HERE/name, PARENT/name
    source, = base.glob('*.kicad_pcb')
    target = folder/source.name
    for p in base.rglob('*'):
        if p.suffix in ('.kicad_dru','.kicad_sch','.kicad_pro','.kicad_mod','.kicad_sym') or p.name.endswith('-lib-table'):
            require(p.read_bytes()==(folder/p.relative_to(base)).read_bytes(),str(p))
    edits = json.loads((folder/'edits.json').read_text())
    change = json.loads((folder/'changes.json').read_text())
    original = json.loads((base/'edits.json').read_text())
    require(edits['stitches']==original['stitches'], 'Stitch inventory')
    old, board = [pcb.LoadBoard(str(p)) for p in (source,target)]
    require(placements(old)==placements(board), 'Placement')
    pads, groups = pad_groups(board)
    require((pads,groups)==pad_groups(old), 'Physical connections or pads changed')
    profile = sh.Polygon(json.loads((PARENT/'pair.json').read_text())[name]['profile_mm'])
    result = dict(board_sha256=sha256(target.read_bytes()).hexdigest(),
                  parent_sha256=sha256(source.read_bytes()).hexdigest(),
                  footprints=len(placements(board)), assigned_pads=len(pads),
                  groups=len(set(groups.values())),stitches=len(edits['stitches']),
                  label_clearance_mm=prior['silk'](board,edits,profile),
                  **compare(old,board,change))
    if name=='signal':
        result.update(serial(old,board,edits['stitches']))
    else:
        result.update(iso7721=prior['domains'](board),kelvin=prior['inspect'](board))
    return result


if __name__=='__main__':
    print(json.dumps(run(sys.argv[1]),sort_keys=True,indent=2))
