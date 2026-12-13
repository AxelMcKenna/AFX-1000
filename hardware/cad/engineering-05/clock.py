"""Walk the saved LINK_BCLK centerline. Count inline pads, bends and via locations."""
from collections import defaultdict
from hashlib import sha256
import json
from math import dist
from pathlib import Path
import sys

import pcbnew as pcb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'power_completion'))
from check_feed_corridors import xy
from check_supply_revision import require


def path(file):
    board = pcb.LoadBoard(str(file))
    net = 'LINK_BCLK'
    graph, vias = defaultdict(list), set()
    pads = {xy(p.GetPosition()):p.GetParentFootprint().GetReference()+'.'+p.GetNumber()
            for p in board.GetPads() if p.GetNetname() == net}
    for track in board.GetTracks():
        if track.GetNetname() != net:
            continue
        if isinstance(track, pcb.PCB_VIA):
            vias.add(xy(track.GetPosition()))
            continue
        require(track.GetWidth() == 200000, 'Clock trace width')
        a,b = xy(track.GetStart()), xy(track.GetEnd())
        for x,y in [(a,b),(b,a)]:
            graph[x].append((y,board.GetLayerName(track.GetLayer())))
    end = 'D_U1001.35'
    pos, = [p for p in pads if pads[p]=='A_R214.2']
    seen, routes, order = set(), [], []
    while True:
        require(pos not in seen, 'Cycle')
        seen.add(pos)
        if pos in pads:
            order.append(pads[pos])
        possible = [(p,l) for p,l in graph[pos] if p not in seen]
        if pads.get(pos) == end:
            require(not possible and len(graph[pos]) == 1, 'Unexpected endpoint')
            break
        require(len(possible)==1, 'Open or branching centerline')
        other, layer = possible[0]
        if pos in vias or pos in pads:
            routes.append(dict(start=pads.get(pos,'via'), layer=layer, points=[pos]))
        require(routes[-1]['layer'] == layer, 'Change without via or pad')
        routes[-1]['points'].append(other)
        pos = other
    require(set(graph)==seen and vias <= seen and set(pads)<=seen, 'Disconnected path')
    require(order == ['A_R214.2','A_J203.2','D_J1005.2',end], 'Pad sequence')
    for row in routes:
        pts = row['points']
        row['length_mm'] = round(sum(dist(x,y) for x,y in zip(pts,pts[1:])),6)
        row['chord_mm'] = round(dist(pts[0],pts[-1]),6)
    return dict(board_sha256=sha256(file.read_bytes()).hexdigest(), pads=order,
                vias=len(vias), segments=len(graph)-1, sections=routes)


def plot(before,after):
    colors = {'B.Cu':'#ac4639','In2.Cu':'#7050ad','In3.Cu':'#19659d','In5.Cu':'#007564'}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1250" height="455" viewBox="0 0 1250 455">',
           '<rect width="1250" height="455" fill="#f4f7fc"/>',
           '<g font-family="sans-serif" fill="#112e47">',
           '<text x="40" y="48" font-size="26" font-weight="bold">S05   /   Audio bit clock</text>',
           '<text x="40" y="79" font-size="16">LINK_BCLK   ·   0.20 mm traces   ·   Front view   ·   Trace width and holes enlarged</text>']
    for i,(label,color) in enumerate(colors.items()):
        x=730+120*i
        svg += [f'<rect x="{x}" y="36" width="23" height="5" fill="{color}"/>',
                f'<text x="{x+30}" y="44" font-size="16">{label}</text>']
    def pt(q):
        return (round(87+(q[0]-89)*9,3),round(125+(q[1]-47)*9,3))
    for r in after['sections']:
        coords = ' '.join('%g,%g'%pt(q) for q in r['points'])
        svg.append(f'<polyline fill="none" stroke="{colors[r["layer"]]}" stroke-width="4" stroke-linejoin="round" points="{coords}"/>')
    for r in after['sections']+[dict(start=after['pads'][-1],points=after['sections'][-1]['points'][-1:])]:
        x,y=pt(r['points'][0])
        label = r['start']
        radius = 5 if label == 'via' else 8
        svg.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="white" stroke="#162e49" stroke-width="3"/>')
        if label!='via':
            dx,dy = {'A_R214.2':(-38,35),'A_J203.2':(-38,34),'D_J1005.2':(-128,-4),'D_U1001.35':(-90,35)}[label]
            svg.append(f'<text x="{x+dx}" y="{y+dy}" font-size="17" font-weight="bold">{label}</text>')
    a,b = [sum(r['length_mm'] for r in row['sections']) for row in (before,after)]
    svg += ['<path d="M40 393H1210" stroke="#c4d3df"/>',
            f'<text x="40" y="428" font-size="17">Planar length   {a:.3f} → {b:.3f} mm      ·      Segments   {before["segments"]} → {after["segments"]}      ·      Five vias      ·      Header loads and vertical travel excluded</text></g></svg>']
    return '\n'.join(svg)+'\n'


if __name__=='__main__':
    old,new = [path(root/'signal/signal_main.kicad_pcb') for root in [HERE.parent/'engineering-04',HERE]]
    (HERE/'signal/clock.svg').write_text(plot(old,new))
    print(json.dumps(dict(before=old,after=new),indent=2))
