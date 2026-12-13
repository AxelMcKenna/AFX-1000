"""Generate a self-contained component and net locator from the saved boards."""
import hashlib
import json
from pathlib import Path
import re
import sys

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'power_completion'))
from check_feed_corridors import polygons, pad_shape, xy


def data(name):
    folder = HERE/name
    path, = folder.glob('*.kicad_pcb')
    profile = json.loads((HERE/'pair.json').read_text())[name]
    if hashlib.sha256(path.read_bytes()).hexdigest() != profile['sha256']:
        raise ValueError('Refresh paired profile checks first')
    edits = json.loads((folder/'edits.json').read_text())
    board = pcb.LoadBoard(str(path))
    rows = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        back = fp.GetLayer() == pcb.B_Cu
        land = []
        for p in fp.Pads():
            x, y = xy(p.GetPosition())
            a, b, c, d = pad_shape(p).bounds
            land.append([p.GetNumber(), p.GetNetname(), x, y, round(c-a,3), round(d-b,3),
                         round(p.GetDrillSize().x/1e6,3)])
        land.sort(key=lambda r:int(r[0]) if r[0].isdigit() else 999)
        court = sh.union_all(list(polygons(fp.GetCourtyard(pcb.B_CrtYd if back else pcb.F_CrtYd))))
        if court.is_empty:
            court = sh.Point(xy(fp.GetPosition())).buffer(1.2)
        label = edits['labels'].get(ref)
        rows[ref] = dict(value=fp.GetValue(), side='B' if back else 'F', pins=land,
                         case=tuple(round(q,4) for q in court.bounds),
                         silk=label, origin=xy(fp.GetPosition()))
    return dict(parts=rows, outline=profile['profile_mm'], sha=profile['sha256'],
                stitches=list(edits['stitches'].values()))


if __name__ == '__main__':
    boards = {k:data(k) for k in ('power','signal')}
    payload = json.dumps(boards, separators=(',',':'), sort_keys=True).replace('<',r'\u003c')
    template = (HERE/'bench.template.html').read_text()
    (HERE/'bench.html').write_text(template.replace('/*BOARDS*/',payload))
