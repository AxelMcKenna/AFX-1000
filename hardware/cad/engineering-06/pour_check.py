"""Compare projected areas and via-to-via continuity on saved supply fills."""
from hashlib import sha256
from pathlib import Path
import json
import sys

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'power_completion'))
from check_supply_planes import fill
from check_feed_corridors import xy


def pairs(shape, points):
    # Only count via centers still covered after shrinking the pour.
    result = set()
    pg = sh.points(points)
    for polygon in sh.get_parts(shape):
        sh.prepare(polygon)
        sites = sh.covers(polygon,pg).nonzero()[0].tolist()
        result.update((a,b) for j,a in enumerate(sites) for b in sites[j+1:])
    return result


def run(name):
    paths = [next((root/name).glob('*.kicad_pcb')) for root in (HERE.parent/'engineering-05',HERE)]
    old, board = [pcb.LoadBoard(str(path)) for path in paths]
    result = {}
    if name=='signal':
        planes = {'D__5V_DIG': [pcb.F_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.B_Cu]}
    else:
        planes = {}
        for net in ('PWR_5V_DIG_SRC','PWR_V5_REG_SRC','PWR_DC_IN'):
            planes[net] = [layer for layer in board.GetEnabledLayers().CuStack()
                           if any(zone.GetNetname()==net and not zone.GetIsRuleArea()
                                  and zone.IsOnLayer(layer)
                                  for b in (old,board) for zone in b.Zones())]
    for net, layers in planes.items():
        sites = sorted(xy(t.GetPosition()) for t in board.GetTracks()
                       if isinstance(t,pcb.PCB_VIA) and t.GetNetname()==net)
        for layer in layers:
            a,b = [fill(t,net,layer) for t in (old,board)]
            gain, loss = b.difference(a), a.difference(b)
            rows = []
            for radius in (0,.1,.2,.3):
                now, then = [pairs(g.buffer(-radius) if radius else g,sites) for g in (b,a)]
                rows.append(dict(erosion_mm=radius, before=len(then),after=len(now),
                                 gains=len(now-then),losses=len(then-now)))
            result[f'{net} {board.GetLayerName(layer)}'] = dict(
                before_mm2=a.area, after_mm2=b.area, added_mm2=gain.area, removed_mm2=loss.area,
                regions=[len(sh.get_parts(g)) for g in (a,b)], via_pairs=rows)
    return dict(board_sha256=sha256(paths[1].read_bytes()).hexdigest(), planes=result)


if __name__=='__main__':
    print(json.dumps(run(sys.argv[1]),indent=2))
