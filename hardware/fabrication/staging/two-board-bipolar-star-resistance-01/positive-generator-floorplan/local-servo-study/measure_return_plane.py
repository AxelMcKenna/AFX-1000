"""Estimate a single ground plane's potential difference between three measured via sites."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pcbnew
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from shapely import Polygon, contains_xy, union_all

from hardware.fabrication.capture_partial_board import polygons


def solve(field, ports, pitch, sheet_ohms, current_a):
    left, top, right, bottom = field.bounds
    x, y = np.meshgrid(np.arange(left + pitch / 2, right, pitch), np.arange(top + pitch / 2, bottom, pitch))
    mask = contains_xy(field, x, y)
    index = np.full(mask.shape, -1)
    index[mask] = np.arange(mask.sum())
    starts, ends = [], []
    for a, b in [(np.s_[:-1, :], np.s_[1:, :]), (np.s_[:, :-1], np.s_[:, 1:])]:
        inside = mask[a] & mask[b] & contains_xy(field, (x[a] + x[b]) / 2, (y[a] + y[b]) / 2)
        starts.append(index[a][inside])
        ends.append(index[b][inside])
    start, end = np.concatenate(starts), np.concatenate(ends)
    edge_start, edge_end = np.r_[start, end], np.r_[end, start]
    adjacency = coo_matrix((np.ones(len(edge_start)), (edge_start, edge_end)), shape=(mask.sum(), mask.sum())).tocsr()
    _, labels = connected_components(adjacency)
    active = labels == np.bincount(labels).argmax()
    retained = active[start] & active[end]
    active_ids = np.flatnonzero(active)
    mapping = np.full(len(active), -1)
    mapping[active_ids] = np.arange(len(active_ids))
    start, end = mapping[start[retained]], mapping[end[retained]]
    count = len(active_ids)
    laplacian = coo_matrix((np.r_[np.ones(2 * len(start)), -np.ones(2 * len(start))],
                            (np.r_[start, end, start, end], np.r_[start, end, end, start])),
                           shape=(count, count)).tocsr()
    xs, ys = x[mask][active_ids], y[mask][active_ids]
    contacts = {name: int(((xs - px) ** 2 + (ys - py) ** 2).argmin()) for name, (px, py) in ports.items()}
    load, source, divider = (contacts[key] for key in ("E_J3:2", "P_C5:2", "P_R22:2"))
    injection = np.zeros(count)
    injection[load], injection[source] = 1, -1
    keep = np.arange(count) != source
    voltage = np.zeros(count)
    voltage[keep] = spsolve(laplacian[keep][:, keep], injection[keep])
    r_loop = voltage[load] * sheet_ohms
    r_divider = (voltage[load] - voltage[divider]) * sheet_ohms
    gaps = {name: float(np.hypot(xs[i] - ports[name][0], ys[i] - ports[name][1])) for name, i in contacts.items()}
    return dict(pitch_mm=pitch, nodes=count, center_to_nearest_mesh_vertex_mm=gaps,
                ground_load_to_source_ohm=r_loop, divider_to_load_transfer_ohm=r_divider,
                ground_load_to_source_uV=r_loop * current_a * 1e6, divider_to_load_uV=r_divider * current_a * 1e6)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("board", type=Path)
    cli.add_argument("geometry", type=Path, help="Local port geometry with the connected via positions")
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    board = pcbnew.LoadBoard(str(args.board))
    layer = board.GetLayerID("In1.Cu")
    field = union_all([Polygon(piece["outer"], piece["holes"]).buffer(0)
                       for zone in board.Zones()
                       if zone.GetNetname() == "PWR_AGND" and not zone.GetIsRuleArea() and zone.IsOnLayer(layer)
                       for piece in polygons(zone.GetFilledPolysList(layer))])
    geometry = json.loads(args.geometry.read_text())["ports"]
    ports = {}
    vias = {item.m_Uuid.AsString(): item for item in board.GetTracks() if item.GetClass() == "PCB_VIA"}
    for name in ("E_J3:2", "P_C5:2", "P_R22:2"):
        port = geometry[name]["nearest_vias_in_group"][0]
        via = vias[port["uuid"]]
        xy = [via.GetPosition().x / 1e6, via.GetPosition().y / 1e6]
        if via.GetNetname() != "PWR_AGND" or xy != port["center_mm"]:
            raise ValueError(f"Ground-via identity or position changed for {name}")
        ports[name] = xy
    current = 0.031219984948448853
    sheet = 0.01724 * (1 + 0.00393 * 65) / 0.070 / 1000
    results = [solve(field, ports, pitch, sheet, current) for pitch in (0.8, 0.6, 0.4)]
    report = dict(board_sha256=hashlib.sha256(args.board.read_bytes()).hexdigest(), layer="In1.Cu",
                  contacts_mm=ports, hot_sheet_ohm_per_square=sheet, copper_um=70, temperature_C=85,
                  source_current_A=current, results=results,
                  scope="One plane, point contacts at nearest mesh vertices. Other planes, barrel spreading, terminal leads and simultaneous loads are excluded.")
    args.output.write_text(json.dumps(report, indent=2) + "\n")
