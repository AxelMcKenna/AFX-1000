"""Verify S04 and P04 from saved KiCad geometry against the S03 and P03 boards."""
from collections import defaultdict
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import runpy
import sys

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'engineering-03'
prior = runpy.run_path(str(PARENT/'check.py'))
from check_supply_planes import fill
from check_supply_revision import require
from verify_routing import uid, placements, tracks, pad_groups


def nm(q):
    return tuple(round(x*1e6) for x in q)


def via_contacts(items, via):
    net, pos = items[via][:2]
    return sorted(k for k,(n,start,end,layer,width,hole) in items.items()
                  if not hole and net==n and pos in (start,end))


def compare(old, board, change):
    a, b = tracks(old), tracks(board)
    log = change['copper']
    modified = {k for k in a.keys() & b.keys() if a[k]!=b[k]}
    require(modified == set(log), 'Undocumented modifications')
    moves = {}
    for k, entry in log.items():
        n,start,end,layer,width,hole = a[k]
        require(entry['net'] == n, k)
        if hole:
            pos,q = map(nm,entry['at'])
            require(pos == start and b[k] == (n,q,q,layer,width,hole), k)
            connected = via_contacts(a,k)
            require(len(connected)>=2 and via_contacts(b,k)==connected, k)
            moves[k] = dict(net=n, traces=connected, distance_mm=round(dist(pos,q)/1e6,6))
        else:
            def endpoint(which, p):
                if which not in entry:
                    return p
                was, now = map(nm,entry[which])
                require(was==p, k)
                return now
            require(b[k] == (n,endpoint('start',start),endpoint('end',end),layer,width,None), k)
    added, removed = set(change['stitches']), set()
    for k,q in change['stitches'].items():
        n,start,end,_,width,hole = b[k]
        require(n=='LINK_AGND' and start==end==nm(q) and (width,hole)==(600000,300000), k)
    for net, row in change.get('split',{}).items():
        layer, width = board.GetLayerID(row['layer']), round(row['width']*1e6)
        added.update(row['added'])
        removed.update(row['removed'])
        for k in row['removed']:
            require(a[k][0]==net and a[k][3:]==(layer,width,None), k)
        for k,(p,q) in row['added'].items():
            require(b[k]==(net,nm(p),nm(q),layer,width,None), k)
        def line(items, keys):
            chain = sh.line_merge(sh.MultiLineString([items[k][1:3] for k in keys]))
            require(chain.geom_type=='LineString' and chain.is_simple, net)
            return {chain.coords[0],chain.coords[-1]}
        require(line(a,row['removed']) == line(b,row['added']), net)
    require(b.keys()-a.keys()==added and a.keys()-b.keys()==removed, 'Trace inventory')
    return dict(moved_vias=moves, changed=len(modified), added=len(added), removed=len(removed),
                retained=len(a)-len(modified)-len(removed))


def serial(old, board, additions):
    before = prior['serial'](old,{})
    after = prior['serial'](board,additions)
    for net, was in before.items():
        now = after[net]
        if net!='LINK_SCL':
            require(was['planar_mm']==now['planar_mm'],net)
        else:
            require(now['planar_mm']<was['planar_mm']+.5,net)
        require(now['outside_projection_mm'] <= was['outside_projection_mm']+.00001, net)
        for (pos,a),(q,b) in zip(was['transitions'],now['transitions'],strict=True):
            require(pos==q and b<=a, net)
    pours = {}
    for layer in (pcb.F_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.B_Cu):
        a,b = [fill(t,'D__5V_DIG',layer) for t in (old,board)]
        diff = a.symmetric_difference(b).area
        require(diff < .00001, f'Digital 5 V pour {layer} changed by {diff} mm²')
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
    require(edits['stitches']==original['stitches'] | change['stitches'], 'Stitch inventory')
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
