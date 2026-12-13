"""Report tight centerline turns on two-track junctions outside their own pads and vias."""
from collections import defaultdict
from hashlib import sha256
from math import atan2, degrees
from pathlib import Path
import sys
import json

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'power_completion'))
from check_feed_corridors import pad_shape, xy


def inspect(path):
    b = pcb.LoadBoard(str(path))
    layers = list(b.GetEnabledLayers().CuStack())
    points = defaultdict(list)
    contacts = []
    for p in b.GetPads():
        contacts.append((p.GetNetname(), {l for l in layers if p.IsOnLayer(l)},pad_shape(p)))
    for t in b.GetTracks():
        if isinstance(t,pcb.PCB_VIA):
            contacts.append((t.GetNetname(), set(layers),
                             sh.Point(xy(t.GetPosition())).buffer(t.GetWidth(pcb.F_Cu)/2e6,quad_segs=64)))
        else:
            a,c = xy(t.GetStart()),xy(t.GetEnd())
            points[t.GetNetname(),t.GetLayer(),a].append(c)
            points[t.GetNetname(),t.GetLayer(),c].append(a)
    tree = sh.STRtree([item[2] for item in contacts])
    bends = []
    covered = 0
    for (net,l,p),ends in points.items():
        if len(ends)!=2 or p in ends:
            continue
        (a,c),(d,e) = ends
        x,y = p
        angle = degrees(atan2(abs((a-x)*(e-y)-(c-y)*(d-x)),(a-x)*(d-x)+(c-y)*(e-y)))
        if angle>=89.99:
            continue
        j = tree.query(sh.Point(p),predicate='dwithin',distance=.0001)
        if any(contacts[i][0]==net and l in contacts[i][1] for i in j):
            covered += 1
            continue
        bends.append(dict(degrees=round(angle,4),net=net,layer=b.GetLayerName(l),xy_mm=p))
    return dict(board_sha256=sha256(path.read_bytes()).hexdigest(), covered=covered,
                exposed=len(bends), sites=sorted(bends,key=lambda row:row['degrees']))


def run(name):
    return {phase:inspect(next((f/name).glob('*.kicad_pcb'))) for phase,f in
            [('before',HERE.parent/'engineering-04'),('after',HERE)]}


if __name__=='__main__':
    print(json.dumps(run(sys.argv[1]),indent=2))
