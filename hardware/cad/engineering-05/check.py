"""Verify S05 and P05 from saved KiCad geometry against the S04 and P04 boards."""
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
PARENT = HERE.parent/'engineering-04'
prior = runpy.run_path(str(HERE.parent/'engineering-03/check.py'))
from check_supply_planes import fill
from check_supply_revision import require
from verify_routing import uid, placements, tracks, pad_groups


def nm(q):
    return tuple(round(x*1e6) for x in q)


def chain(items, keys, net, layer, width):
    segments = []
    for k in keys:
        n,a,b,l,w,d = items[k]
        require((n,l,w,d)==(net,layer,width,None), k)
        segments.append([a,b])
    line = sh.line_merge(sh.MultiLineString(segments))
    require(line.geom_type=='LineString' and line.is_simple and not line.is_ring, net)
    return line


def angles(line):
    pts = list(line.coords)
    result = []
    for (x,y),(u,v),(a,b) in zip(pts,pts[1:],pts[2:]):
        dot = (x-u)*(a-u)+(y-v)*(b-v)
        cross = (x-u)*(b-v)-(y-v)*(a-u)
        result.append(round(degrees(atan2(abs(cross),dot)),4))
    return result


def compare(old, board, change):
    original, final = tracks(old), tracks(board)
    current = original.copy()
    layers = list(board.GetEnabledLayers().CuStack())
    log = []
    for row in change:
        net = row['net']
        layer = layers[row['layer']]
        width = round(row['width']*1e6)
        initial = chain(current,row['removed'],net,layer,width)
        for k in row['removed']:
            del current[k]
        for k,(p,q) in row['added'].items():
            require(k not in current, k)
            current[k] = (net,nm(p),nm(q),layer,width,None)
        revised = chain(current,row['added'],net,layer,width)
        require({initial.coords[0],initial.coords[-1]}=={revised.coords[0],revised.coords[-1]},net)
        before, after = angles(initial), angles(revised)
        require(min(before)<90 and min(after,default=180)>=90 and revised.length<=initial.length+1,net)
        log.append(dict(net=net, layer=board.GetLayerName(layer), width_mm=row['width'],
                        old_angles=before,new_angles=after,
                        before_mm=round(initial.length/1e6,6),after_mm=round(revised.length/1e6,6),
                        before=[[v/1e6 for v in p] for p in initial.coords],
                        after=[[v/1e6 for v in p] for p in revised.coords]))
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
