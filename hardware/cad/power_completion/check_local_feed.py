"""Estimate local P_L20.2 to P_J23.1 DC resistance from saved KiCad fills.

Usage: python check_local_feed.py BOARD_DIRECTORY [EIGHT_LAYER_PARENT_FOR_TEN_LAYER]
Requires KiCad 10 pcbnew, NumPy, Shapely 2 and SciPy. Four-neighbour sheet
mesh. Each bore rim is a single node on each sheet. Barrel links follow
a cylindrical shell. Ideal equipotential solder lands, no contacts or
other layers. This is a sensitivity study, not a stackup specification.
"""
import hashlib
import json
from math import pi
from pathlib import Path
import sys

import numpy as np
import pcbnew as pcb
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, laplacian
from scipy.sparse.linalg import spsolve
from shapely import Point, box, contains_xy, prepare, union_all

from check_feed_corridors import pad_shape, xy
from check_supply_planes import fill

NET = 'PWR_5V_DIG_SRC'
WINDOW = box(172, 109, 212, 129)
RHO = 17.24  # mOhm per square for 1 um copper at 20 C
ALPHA = 0.00393


def electrodes(region, step, offset, sites, rim, terminals, window=WINDOW):
    x0, y0, x1, y1 = window.bounds
    xx, yy = np.meshgrid(np.arange(x0 + step/2, x1, step), np.arange(y0 + step/2, y1, step))
    prepare(region)
    keep = contains_xy(region, xx, yy)
    x, y = xx[keep], yy[keep]
    ids = np.full(x.size, -1)
    for index, (a, b) in enumerate(sites):
        disk = (x-a)**2 + (y-b)**2 <= np.broadcast_to(rim, (len(sites),))[index]**2
        if not disk.any() or (ids[disk] >= 0).any():
            raise ValueError('Unresolved via at mesh pitch')
        ids[disk] = index + offset
    for index, pad in enumerate(terminals):
        is_pad = contains_xy(pad, x, y)
        if not is_pad.any() or (ids[is_pad] >= 0).any():
            raise ValueError('Unresolved terminal')
        ids[is_pad] = index
    return keep, ids


def solve(layers, terminals, sites, step, wall, length, outer, inner, window=WINDOW, bore=.30,
          trace_rho=RHO, barrel_rho=RHO, alpha=ALPHA):
    count = len(sites)
    source = np.arange(2, count+2)
    depths = np.atleast_1d(length)
    if len(depths) != len(layers)-1 or (np.diff(np.r_[0, depths]) <= 0).any():
        raise ValueError('Require one increasing depth per buried layer')
    # area = pi * (finished bore + wall) * wall, in square mm
    edges = []
    for i, delta in enumerate(np.diff(np.r_[0, depths])):
        barrel = barrel_rho * delta / (pi * (bore + wall/1000) * wall)
        edges.append((source+i*count, source+(i+1)*count, np.broadcast_to(1/barrel, (count,))))
    first = 2 + len(layers)*count
    for i, region in enumerate(layers):
        thickness = inner if i else outer
        keep, ids = electrodes(region, step, 2+i*count, sites, bore/2, terminals if not i else [], window)
        free = ids < 0
        ids[free] = np.arange(first, first + free.sum())
        first += free.sum()
        grid = np.full(keep.shape, -1)
        grid[keep] = ids
        for g in (grid, grid.T):
            a, b = g[1:].ravel(), g[:-1].ravel()
            good = (a >= 0) & (b >= 0) & (a != b)
            edges.append((a[good], b[good], np.full(good.sum(), thickness/trace_rho)))
    a, b, conductance = map(np.concatenate, zip(*edges))
    adj = coo_matrix((conductance, (a, b)), shape=(first, first)).tocsr()
    adj += adj.T
    _, groups = connected_components(adj)
    if not (groups[:2+len(layers)*count] == groups[0]).all():
        raise ValueError('Missing feed or via connection')
    free = groups == groups[0]
    free[:2] = False
    matrix = laplacian(adj).tocsr()
    voltage = np.zeros(first)
    voltage[0] = 1
    voltage[free] = spsolve(matrix[free][:, free], -(matrix @ voltage)[free])
    current = matrix @ voltage
    if abs(current[0] + current[1]) > 1e-7 or current[0] <= 0:
        raise ValueError('Current does not balance')
    # Current in the first segment of each bore is the net transfer from F.Cu.
    a, b, g = edges[0]
    fractions = (voltage[a] - voltage[b]) * g / current[0]
    for a, b, g in edges[:len(depths)]:
        if abs(((voltage[a] - voltage[b]) * g).sum()) > 1e-7:
            raise ValueError('Transfer current does not balance')
    return dict(pitch_mm=step, outer_um=outer, inner_um=inner, wall_um=wall,
                transfer_depth_mm=length, milliohms_20C=round(1/current[0], 5),
                milliohms_85C=round((1+65*alpha)/current[0], 5),
                peak_via_fraction=round(float(abs(fractions).max()), 5),
                peak_via_mm=sites[abs(fractions).argmax()])


def measure(folder, parent=None):
    path = folder / 'power_protection.kicad_pcb'
    board = pcb.LoadBoard(str(path.resolve()))
    ten = board.GetCopperLayerCount() == 10
    if ten != bool(parent):
        raise ValueError('For the ten-layer option, supply the parent directory as argument two')
    center = pcb.In6_Cu if ten else pcb.In4_Cu
    data = json.loads(((parent or folder) / 'local23.json').read_text())
    sites = [tuple(x) for x in data['src'] + data['sink']] + [(175.5, 122.6), (176.5, 122.6)]
    vias = {xy(t.GetPosition()) for t in board.GetTracks()
            if isinstance(t, pcb.PCB_VIA) and t.GetNetname() == NET
            and t.GetViaType() == pcb.VIATYPE_THROUGH and t.GetDrillValue() == 300000
            and t.GetWidth(pcb.F_Cu) == t.GetWidth(center) == 600000}
    if set(sites) - vias:
        raise ValueError('Feeder via geometry changed')
    terminals = []
    for ref, number in [('P_L20', '2'), ('P_J23', '1')]:
        pad = board.FindFootprintByReference(ref).FindPadByNumber(number)
        if pad.GetNetname() != NET:
            raise ValueError('Feed pad assignment changed')
        terminals.append(pad_shape(pad))
    layers = []
    for layer in (pcb.F_Cu, center):
        sheets = fill(board, NET, layer).intersection(WINDOW)
        lands = [Point(p).buffer(.30) for p in sites]
        if layer == pcb.F_Cu:
            lands.extend(terminals)
        layers.append(union_all([sheets, *lands]))
    cases = [(s, 50, 0.90, 85, 70) for s in (0.10, 0.075, 0.05)]
    cases.extend([(0.075, 50, 1.60, 85, 70), (0.075, 25, 0.90, 35, 35)])
    if ten:
        cases.insert(3, (.075, 50, 1.10, 85, 70))
    results = [solve(layers, terminals, sites, *case) for case in cases]
    additional = {}
    if ten:
        # E28 comparison assumptions from rail_disconnect/revision28/generate.py.
        # Retain this board's geometry, copper and plating thicknesses.
        for depth in (.90, 1.10):
            example = solve(layers, terminals, sites, .075, 50, depth, 85, 70,
                            trace_rho=18.0, barrel_rho=20.0, alpha=.0041)
            example.update(material_case='E28 sensitivity', trace_rho_nOhm_m=18.0,
                           barrel_rho_nOhm_m=20.0, alpha_per_C=.0041)
            results.append(example)
        sheets = [layers[0]]
        for layer in (pcb.In4_Cu, pcb.In5_Cu):
            region = fill(board, NET, layer).intersection(WINDOW)
            if not all(region.covers(Point(site)) for site in sites):
                raise ValueError('Digital regulator or stud bank misses a new sheet')
            sheets.append(union_all([region, *(Point(site).buffer(.30) for site in sites)]))
        sheets.append(layers[1])
        parallel = []
        for step, wall, outer, inner, trace, bore, alpha in (
                (.10, 50, 85, 70, RHO, RHO, ALPHA),
                (.075, 50, 85, 70, RHO, RHO, ALPHA),
                (.05, 50, 85, 70, RHO, RHO, ALPHA),
                (.075, 50, 85, 70, 18., 20., .0041),
                (.075, 25, 35, 35, RHO, RHO, ALPHA)):
            row = solve(sheets, terminals, sites, step, wall, [.70, .90, 1.10], outer, inner,
                        trace_rho=trace, barrel_rho=bore, alpha=alpha)
            row.update(trace_rho_nOhm_m=trace, barrel_rho_nOhm_m=bore, alpha_per_C=alpha)
            parallel.append(row)
        additional = dict(single_layer_control='In6.Cu', parallel_layers=['In4.Cu','In5.Cu','In6.Cu'],
                          parallel_cases=parallel)
    return dict(board_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                net=NET, terminals=['P_L20.2', 'P_J23.1'], local_limit_milliohms=1,
                window_mm=WINDOW.bounds, transfer_vias=len(sites),
                cases=results, **additional)


if __name__ == '__main__':
    print(json.dumps(measure(*(Path(s) for s in sys.argv[1:])), indent=2))
