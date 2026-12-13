"""Generate the standalone front-track and return-via comparison."""
from hashlib import sha256
from html import escape
import json
from math import dist
from pathlib import Path
import sys

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'engineering-03'
sys.path.insert(0,str(HERE.parent/'power_completion'))
from check_feed_corridors import xy


def read(folder, filename):
    return json.loads((folder/filename).read_text())


def load(folder, name):
    file, = (folder/name).glob('*.kicad_pcb')
    expected = read(folder,'pair.json')[name]['sha256']
    if sha256(file.read_bytes()).hexdigest()!=expected:
        raise ValueError(file)
    board = pcb.LoadBoard(str(file))
    holes = {p.GetParentFootprint().GetReference():(xy(p.GetPosition()),p.GetDrillSize().x/2e6)
             for p in board.GetPads() if p.GetAttribute()==pcb.PAD_ATTRIB_NPTH}
    traces, vias = [], []
    for t in board.GetTracks():
        if isinstance(t,pcb.PCB_VIA):
            vias.append((t.GetNetname(),xy(t.GetPosition()),t.GetWidth(pcb.F_Cu)/2e6,t.GetDrillValue()/2e6))
        elif t.GetLayer()==pcb.F_Cu:
            traces.append((t.GetNetname(),xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth()/1e6))
    for pad in board.GetPads():
        if pad.GetNetname()=='LINK_AGND' and pad.GetDrillSize().x:
            vias.append(('LINK_AGND',xy(pad.GetPosition()),pad.GetSize().x/2e6,pad.GetDrillSize().x/2e6))
    return holes,traces,vias


def panel(board, region, distance, half, label):
    holes,traces,vias = board
    ref,net,center,point = region
    x,y=center
    clip=sh.box(x-half-.6,y-half-.6,x+half+.6,y+half+.6)
    parts = [f'<figure><figcaption>{label}<strong>{distance:.3f} mm</strong></figcaption>',
             f'<svg role="img" aria-label="{label}, {ref}" viewBox="{x-half} {y-half} {2*half} {2*half}">']
    def dot(p,r,color,extra=''):
        parts.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="{r}" fill="{color}" {extra}/>')
    def wire(a,b,width,color,extra=''):
        parts.append(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{color}" stroke-width="{width}" stroke-linecap="round" {extra}/>')
    if not net:
        dot(center,2.4,'#422f34','stroke="#ff8973" stroke-width=".025"')
        dot(center,holes[ref][1],'#091621','stroke="#95696a" stroke-width=".02"')
    for n,a,b,w in traces:
        if not clip.intersects(sh.LineString([a,b])):
            continue
        parts.append('<g><title>'+escape(n)+'</title>')
        wire(a,b,w,'#55dbcb' if n==net else '#d4a260' if not net else '#637b91')
        parts.append('</g>')
    for n,p,r,h in vias:
        if not clip.contains(sh.Point(p)):
            continue
        parts.append('<g><title>'+escape(n)+'</title>')
        color = '#55dbcb' if n==net else '#d4a260'
        if net and n=='LINK_AGND':
            color='#caf384'
        dot(p,r,color)
        dot(p,h,'#091621')
        parts.append('</g>')
    if net:
        q = min((p for n,p,r,h in vias if n=='LINK_AGND'),key=lambda p:dist(p,point))
        if abs(dist(point,q)-distance)>.0001:
            raise ValueError((ref,q,distance))
        wire(point,q,.04,'#fff','stroke-dasharray=".1,.08"')
        for pos in [point,q]:
            dot(pos,.38,'none','stroke="#fff" stroke-width=".026"')
    parts.append('</svg></figure>')
    return ''.join(parts)


def render():
    folders = [PARENT,HERE]
    mounts = [read(f,'mounts.json')['boards'] for f in folders]
    serial = read(HERE,'signal/verification.json')
    nav, pages = [], []
    def add(region, measures, name, boards):
        i = len(nav)
        ref,net,center,point = region
        half=4
        if net:
            coords = [point]+[min((p for n,p,r,h in data[2] if n=='LINK_AGND'),
                                  key=lambda p:dist(p,point)) for data in boards]
            limits = [(min(seq),max(seq)) for seq in zip(*coords)]
            center = tuple((a+b)/2 for a,b in limits)
            half = max(4, int(max(b-a for a,b in limits)/2+1.8))
            region = ref,net,center,point
        nav.append(f'<option value="{i}">{ref}</option>')
        kind='Distance to nearest drilled ground return' if net else 'Clearance beyond washer envelope'
        note = ('The white line links the signal transition to the nearest drilled ground return. Lime marks ground vias and drilled ground pads. '
                'The inner signal traces are hidden.' if net else
                'The coral disc includes the 2.25 mm washer radius and 0.15 mm registration allowance. '
                'The central hole is unplated.')
        pages.append(f'<section id="view{i}"><div class="row"><h2>{ref}</h2><span>{kind}</span></div><div class="pair">')
        for j,board in enumerate(boards):
            pages.append(panel(board,region,measures[j],half,('S' if name=='signal' else 'P')+'0'+str(j+3)))
        pages.append(f'</div><p>{note}</p><small>View center in mm &nbsp; X {center[0]:.3f} &nbsp; Y {center[1]:.3f} &nbsp; · &nbsp; {2*half} × {2*half} mm</small></section>')
    for name in ['power','signal']:
        boards = [load(f,name) for f in folders]
        for ref in (['N_H102','N_H101','H_NEW1','H_NEW3','H_NEW4','H_NEW5','H_NEW8']
                    if name=='power' else ['D_H4']):
            measures=[m[name]['minimum_conservative_gap_mm'][ref]['gap'] for m in mounts]
            add((ref,None,boards[0][0][ref][0],None),measures,name,boards)
        if name=='signal':
            for net,r in serial['before'].items():
                for (p,a),(q,b) in zip(r['transitions'],serial['after'][net]['transitions'],strict=True):
                    if b>=a:
                        continue
                    ref = net.split('/')[-1]+' at '+str(p[0])+', '+str(p[1])
                    add((ref,net,p,p),[a,b],name,boards)
    template = (HERE/'review.template.html').read_text()
    return template.replace('<!--LIST-->',''.join(nav)).replace('<!--VIEWS-->','\n'.join(pages))


if __name__=='__main__':
    (HERE/'review.html').write_text(render())
