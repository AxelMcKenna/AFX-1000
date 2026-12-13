"""Trace one on-board digital feed and estimate resistance of its In4 fill.

Run with a board directory as argument. Requires KiCad 10 pcbnew, NumPy,
Shapely 2 and SciPy. Four-neighbor resistor mesh on square pixels with
ideal equipotential source and drain disks. Branch taps are open. Excludes
other layers, plating, contacts, tracks, load and manufacturing tolerances.
"""

import hashlib
import json
from math import dist
from pathlib import Path
import sys

import numpy as np
import pcbnew as pcb
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, laplacian
from scipy.sparse.linalg import spsolve
from shapely import LineString, Point, contains_xy, prepare, union_all

from check_supply_planes import fill

NET = 'PWR_5V_DIG_SRC'
SOURCE = ((175.5, 122.6), (176.5, 122.6))
DRAIN = ((127.5, 113.7), (127.7, 114.5))
RHO_20 = 1.724e-8


def squares(region, step):
    """Return the resistance in multiples of sheet resistance."""
    x0, y0, x1, y1 = region.bounds
    xx, yy = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    inside = contains_xy(region, xx, yy)
    indices = np.full(inside.shape, -1)
    indices[inside] = np.arange(inside.sum())
    # No diagonal contacts between pixels touching only at a corner.
    u = np.concatenate((indices[1:].ravel(), indices[:, 1:].ravel()))
    v = np.concatenate((indices[:-1].ravel(), indices[:, :-1].ravel()))
    ok = (u >= 0) & (v >= 0)
    adj = coo_matrix((np.ones(ok.sum()), (u[ok], v[ok])), shape=(inside.sum(),) * 2).tocsr()
    adj += adj.T
    _, groups = connected_components(adj, directed=False)
    x, y = xx[inside], yy[inside]

    def terminal(sites):
        disks = [(x - a)**2 + (y - b)**2 <= 0.30**2 for a, b in sites]
        if not all(d.any() for d in disks):
            raise ValueError('Missing via in mesh')
        return np.logical_or.reduce(disks)

    high, low = terminal(SOURCE), terminal(DRAIN)
    components = np.unique(groups[high | low])
    if len(components) != 1:
        raise ValueError(f'Disconnected terminals at {step} mm pitch')
    free = (groups == components[0]) & ~(high | low)
    matrix = laplacian(adj).tocsr()
    voltage = high.astype(float)
    voltage[free] = spsolve(matrix[free][:, free], -(matrix @ voltage)[free])
    flux = matrix @ voltage
    if abs(flux[high].sum() + flux[low].sum()) > 1e-7 or not 0 < flux[high].sum():
        raise ValueError('Mesh current does not balance')
    return 1 / flux[high].sum()


def measure(folder):
    path = folder / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path.resolve()))

    def xy(point):
        return tuple(v / 1e6 for v in point)

    vias, tracks = {}, {}
    for t in board.GetTracks():
        if t.GetNetname() != NET:
            continue
        if isinstance(t, pcb.PCB_VIA):
            if t.GetViaType() == pcb.VIATYPE_THROUGH:
                vias[xy(t.GetPosition())] = t.GetWidth(pcb.In4_Cu) / 1e6
        elif t.GetLayer() == pcb.F_Cu:
            tracks[frozenset((xy(t.GetStart()), xy(t.GetEnd())))] = t.GetWidth() / 1e6
    if any(vias.get(p) != 0.60 for p in SOURCE + DRAIN):
        raise ValueError('Digital feed via positions or sizes changed')
    pad = board.FindFootprintByReference('P_L20').FindPadByNumber('2')
    stud = board.FindFootprintByReference('E_J11').FindPadByNumber('1')
    if pad.GetNetname() != NET or stud.GetNetname() != NET:
        raise ValueError('Digital supply pins changed')
    feed = ((176.025, 125.14), (176.025, 120.85))
    if not pad.HitTest(pcb.VECTOR2I(*(round(v * 1e6) for v in feed[0]))):
        raise ValueError('Feed misses inductor pad')
    if not LineString(feed).crosses(LineString(SOURCE)):
        raise ValueError('Feed misses via crossbar')
    for ends, width in [(feed, 1.0), (SOURCE, 0.6), *(([xy(stud.GetPosition()), p], 0.8) for p in DRAIN)]:
        if tracks.get(frozenset(ends)) != width:
            raise ValueError(f'Missing {width} mm trace at {ends}')
    copper = fill(board, NET, pcb.In4_Cu)
    if not any(all(poly.covers(Point(p)) for p in SOURCE + DRAIN)
               for poly in getattr(copper, 'geoms', [copper])):
        raise ValueError('No shared digital plane at the four vias')
    region = union_all([copper, *(Point(p).buffer(0.30) for p in SOURCE + DRAIN)])
    prepare(region)
    data = []
    for step in (0.15, 0.10, 0.075):
        count = squares(region, step)
        data.append(dict(pitch_mm=step, squares=round(count, 6),
                         example_milliohms=round(count * RHO_20 / 70e-6 * 1000, 5)))
    sizing = {}
    for ref, pin, target in [('P_L20', '2', 'P_J23'), ('P_U22', '10', 'P_J24')]:
        start = xy(board.FindFootprintByReference(ref).FindPadByNumber(pin).GetPosition())
        end = xy(board.FindFootprintByReference(target).GetPosition())
        length = dist(start, end)
        sizing[ref + '.' + pin + ' to ' + target] = dict(
            center_distance_mm=round(length, 5),
            uniform_width_mm_at_85um_for_1mohm=round(length * RHO_20 / 85e-6 / 0.001, 4))
    return dict(board_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                net=NET, inductor='P_L20.2', disconnect_stud='E_J11.1',
                source_vias_mm=SOURCE, stud_vias_mm=DRAIN, layer='In4.Cu',
                example_thickness_um=70, temperature_C=20, resistivity_ohm_m=RHO_20,
                mesh=data, local_feed_examples=sizing, installed_link_verified=False)


if __name__ == '__main__':
    print(json.dumps(measure(Path(sys.argv[1])), indent=2))
