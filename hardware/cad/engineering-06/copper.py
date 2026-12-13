"""Reconstruct local copper from saved traces, pad shapes, vias and filled zones.

Report interior corners in the dielectric at previously flagged junctions.
Coordinates in mm. Pad polygon tolerance is 1 µm. Circular track and via
boundaries use 32 chords per quadrant.
"""
import hashlib
import json
from math import atan2, degrees, dist
from pathlib import Path
import sys

import shapely as sh

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'power_completion'))

RADIUS = .80
HALF = 2.25


def pockets(merged, center):
    # Exterior rings run counterclockwise, holes clockwise. A right turn
    # identifies a concavity in copper. Measure the smaller angle in the gap.
    found = []
    for g in sh.get_parts(sh.orient_polygons(merged)):
        if g.geom_type!='Polygon' or g.is_empty:
            continue
        for ring in [g.exterior,*g.interiors]:
            pts = list(ring.coords)[:-1]
            for i,(x,y) in enumerate(pts):
                if dist((x,y),center)>RADIUS:
                    continue
                (a,b),(c,d) = pts[i-1],pts[(i+1)%len(pts)]
                outer = (a-x)*(d-y)-(b-y)*(c-x)
                dot = (a-x)*(c-x)+(b-y)*(d-y)
                if outer>0 and dot>0:
                    angle = degrees(atan2(outer,dot))
                    if angle<89.99:
                        found.append(dict(degrees=round(angle,3),xy_mm=[round(x,6),round(y,6)]))
    return found


def encode(shape):
    return [[[[round(x,5),round(y,5)] for x,y in list(ring.coords)[:-1]]
             for ring in [g.exterior,*g.interiors]]
            for g in sh.get_parts(shape) if g.geom_type=='Polygon' and g.area>1e-8]


def extract(path,sites):
    import pcbnew as pcb
    from check_feed_corridors import xy, polygons
    b = pcb.LoadBoard(str(path))
    layers = {s['layer']: b.GetLayerID(s['layer']) for s in sites}
    nets = []
    shapes = []
    on = []
    drills = []
    def add(n,g,ls):
        if not g.is_empty:
            shapes.append(g)
            nets.append(n)
            on.append(ls)
    for item in b.GetTracks():
        n = item.GetNetname()
        if isinstance(item,pcb.PCB_VIA):
            p = sh.Point(xy(item.GetPosition()))
            add(n,p.buffer(item.GetWidth(pcb.F_Cu)/2e6,quad_segs=32),set(layers.values()))
            drills.append(p.buffer(item.GetDrillValue()/2e6,quad_segs=24))
        elif item.GetLayer() in layers.values():
            g = sh.LineString([xy(item.GetStart()),xy(item.GetEnd())])
            add(n,g.buffer(item.GetWidth()/2e6,quad_segs=32),{item.GetLayer()})
    for p in b.GetPads():
        ls = {l for l in layers.values() if p.IsOnLayer(l)}
        if not ls:
            continue
        if p.GetDrillSize().x:
            drill = p.GetEffectiveHoleShape()
            drills.append(sh.LineString([xy(drill.GetStart()),xy(drill.GetEnd())]).buffer(drill.GetWidth()/2e6,quad_segs=32))
        if p.GetAttribute()==pcb.PAD_ATTRIB_NPTH:
            continue
        for l in ls:
            poly = pcb.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(poly,l,0,1000,pcb.ERROR_OUTSIDE)
            add(p.GetNetname(),sh.union_all(list(polygons(poly))),{l})
    for zone in b.Zones():
        if zone.GetIsRuleArea():
            continue
        for l in layers.values():
            if zone.IsOnLayer(l):
                for g in polygons(zone.GetFilledPolysList(l)):
                    add(zone.GetNetname(),g,{l})
    index, holes = sh.STRtree(shapes),sh.STRtree(drills)
    results = []
    for s in sites:
        x,y = s['xy_mm']
        box = sh.box(x-HALF,y-HALF,x+HALF,y+HALF)
        pieces = [[],[]]
        for i in index.query(box):
            if layers[s['layer']] in on[i]:
                pieces[int(nets[i]!=s['net'])].append(shapes[i].intersection(box))
        voids = sh.union_all([drills[i] for i in holes.query(box)])
        own, rest = [sh.union_all(gs).difference(voids).buffer(0) for gs in pieces]
        results.append(dict(own=encode(own),other=encode(rest),area_mm2=round(own.area,6),
                            pockets=pockets(own,(x,y))))
    return results


def audit(name):
    sites = json.loads((HERE.parent/'engineering-05'/name/'bends.json').read_text())['after']['sites']
    hashes = {}
    for phase,root in [('before',HERE.parent/'engineering-05'),('after',HERE)]:
        path, = (root/name).glob('*.kicad_pcb')
        hashes[phase] = hashlib.sha256(path.read_bytes()).hexdigest()
        for site,result in zip(sites,extract(path,sites),strict=True):
            site[phase] = result
    return dict(hashes=hashes,half_mm=HALF,radius_mm=RADIUS,sites=sites)


if __name__=='__main__':
    print(json.dumps(audit(sys.argv[1]),separators=(',',':')))
