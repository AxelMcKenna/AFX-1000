"""Build the two offline review views from the saved calculations."""
import csv
import json
from pathlib import Path

import numpy as np
from clock_load import N, PERIOD, pulse, transfer

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_text())


def traces(clock, study):
    if clock['board_sha256']!=study['board_sha256']:
        raise ValueError('Refresh clock sweep')
    omega = 2*np.pi*np.arange(1,N//2,2)/PERIOD
    rows = []
    for r in study['scenarios']:
        h = transfer(omega,clock['sections'],r['z_ohm'],r['ps_per_mm'],study['via_pF'],
                     r['each_header_pF'],r['receiver_pF'],r['driver_ohm']+r['series_ohm'])
        t,y = pulse(h,r['source_rise_ns'])
        if abs(max(y)-r['peak_fraction'])>.00001:
            raise ValueError('Inconsistent simulation')
        values = y[(t>=-1)&(t<=19)][::4]
        rows.append(dict(**r, samples=np.round(values*10000).astype(int).tolist()))
    return rows


def build():
    ops = []
    sites = []
    for name in ['signal','power']:
        result = read(name+'/verification.json')
        bends = read(name+'/bends.json')
        if result['board_sha256']!=bends['after']['board_sha256']:
            raise ValueError('Refresh angle audit')
        copper = read(name+'/copper.json')
        if copper['hashes']!={'before':result['parent_sha256'],'after':result['board_sha256']}:
            raise ValueError('Refresh local copper')
        sites.extend(dict(**row,board=name,index=i+1) for i,row in enumerate(copper['sites']))
        ops.extend(dict(**row,board=name,index=i+1) for i,row in enumerate(result['operations']))
    with (HERE/'etch-review.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['board','site','net','layer','x_mm','y_mm','gap_deg','prior_gap_within_5um'])
        for site in sites:
            for tip in site['after']['pockets']:
                xy = tip['xy_mm']
                same = any(np.linalg.norm(np.subtract(xy,q['xy_mm']))<=.005
                           and abs(q['degrees']-tip['degrees'])<=.1 for q in site['before']['pockets'])
                writer.writerow([site['board'],site['index'],site['net'],site['layer'],*xy,
                                 tip['degrees'],same])
    wave = traces(read('signal/clock.json')['after'],read('signal/clock-load.json'))
    data = json.dumps(dict(ops=ops,sites=sites,wave=wave),separators=(',',':')).replace('<',r'\u003c')
    template = (HERE/'review.template.html').read_text()
    (HERE/'review.html').write_text(template.replace('/*DATA*/',data))


if __name__=='__main__':
    build()
