"""Check a filled KiCad board for unintended protected-rail sensing contacts."""
import argparse
import hashlib
import json
from pathlib import Path

import pcbnew
from shapely import Point, Polygon, union_all

from hardware.fabrication.capture_partial_board import polygons


def region(outline):
    shape = pcbnew.SHAPE_POLY_SET(outline)
    shape.Unfracture()
    return union_all(
        [Polygon(part["outer"], part["holes"]).buffer(0) for part in polygons(shape)]
    )


def polygon(item, layer):
    outline = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(outline, layer, 0, 500, pcbnew.ERROR_OUTSIDE)
    copper = region(outline)
    if item.GetClass() == "PCB_VIA":
        drill = item.GetDrillValue()
    elif item.GetClass() == "PAD":
        drill = item.GetDrillSize().x
    else:
        drill = 0
    if drill:
        center = item.GetPosition()
        hole = Point(center.x / 1e6, center.y / 1e6).buffer(drill / 2e6, quad_segs=40)
        copper = copper.difference(hole)
    return copper


def uid(item):
    return item.m_Uuid.AsString()


def connected(board, pad):
    return {uid(pad)} | {uid(item) for item in board.GetConnectivity().GetConnectedItems(pad)}


def verify(path, ledger):
    board = pcbnew.LoadBoard(str(path))
    net = "PWR_P19"
    tap = board.FindFootprintByReference("E_J3").FindPadByNumber("1")
    monitor = board.FindFootprintByReference("M_R7").FindPadByNumber("1")
    additions = set(ledger["added"])
    tracks = list(board.GetTracks())
    branch = [item for item in tracks if uid(item) in additions]
    if {uid(item) for item in branch} != additions or any(item.GetNetname() != net for item in branch):
        raise ValueError("The board does not contain the expected PWR_P19 sensing branch")
    board.BuildConnectivity()
    before = board.GetConnectivity().GetUnconnectedCount(False)
    if uid(monitor) not in connected(board, tap):
        raise ValueError("The monitoring input does not reach the load connector")

    old = [item for item in [*tracks, *board.GetPads()] if item.GetNetname() == net and uid(item) not in additions]
    contacts = []
    for layer in board.GetEnabledLayers().CuStack():
        name = board.GetLayerName(layer)
        landing = polygon(tap, layer)
        objects = [(uid(item), polygon(item, layer)) for item in old if item.IsOnLayer(layer)]
        zones = [(uid(zone), region(zone.GetFilledPolysList(layer)))
                 for zone in board.Zones()
                 if zone.GetNetname() == net and zone.IsOnLayer(layer) and not zone.GetIsRuleArea()]
        for item in branch:
            if not item.IsOnLayer(layer):
                continue
            metal = polygon(item, layer)
            for kind, collection in (("fixed", objects), ("zone", zones)):
                for target, other in collection:
                    if not metal.intersects(other):
                        continue
                    touching = metal.intersection(other)
                    contacts.append({
                        "branch_uuid": uid(item),
                        "branch_kind": item.GetClass(),
                        "layer": name,
                        "other_uuid": target,
                        "other_kind": kind,
                        "overlap_mm2": touching.area,
                        "outside_connector_land_mm2": touching.difference(landing.buffer(0.001)).area,
                    })
    # A complete refill can retain a disconnected pour entirely inside a
    # signal via. It contributes no new conductive path beyond the barrel.
    # Check the whole touching polygon, every same-net fixed item on this
    # layer, and every other same-net zone before classifying that contact.
    isolated = []
    by_uuid = {uid(item): item for item in branch}
    zone_by_uuid = {uid(zone): zone for zone in board.Zones() if not zone.GetIsRuleArea()}
    for row in contacts:
        if row["other_kind"] != "zone" or row["branch_kind"] != "PCB_VIA":
            continue
        via = by_uuid[row["branch_uuid"]]
        layer = board.GetLayerID(row["layer"])
        metal = polygon(via, layer)
        outer = pcbnew.SHAPE_POLY_SET()
        via.TransformShapeToPolygon(outer, layer, 0, 500, pcbnew.ERROR_OUTSIDE)
        silhouette = region(outer)
        zone = zone_by_uuid[row["other_uuid"]]
        filled = region(zone.GetFilledPolysList(layer))
        pieces = getattr(filled, "geoms", [filled])
        touching = [piece for piece in pieces if metal.intersects(piece)]
        if not touching:
            continue
        island = union_all(touching)
        extra = island.difference(silhouette).area
        if extra > 1e-9:
            continue
        fixed = [uid(item) for item in old if item.IsOnLayer(layer)
                 and polygon(item, layer).intersects(island)]
        other_branches = [uid(item) for item in branch if uid(item) != uid(via)
                          and item.IsOnLayer(layer) and polygon(item, layer).intersects(island)]
        neighbors = [key for key, other in zone_by_uuid.items() if key != uid(zone)
                     and other.GetNetname() == net and other.IsOnLayer(layer)
                     and region(other.GetFilledPolysList(layer)).intersects(island)]
        if not (fixed or neighbors or other_branches):
            row["isolated_inside_via"] = True
            isolated.append({"via": uid(via), "layer": row["layer"], "zone": uid(zone),
                             "island_mm2": island.area, "outside_via_mm2": extra,
                             "other_fixed_contacts": fixed, "other_branch_contacts": other_branches,
                             "other_zone_contacts": neighbors})
    for item in branch:
        board.Remove(item)
    board.BuildConnectivity()
    after = board.GetConnectivity().GetUnconnectedCount(False)
    load_group = connected(board, tap)
    monitor_group = connected(board, monitor)
    if after != before + 1 or load_group & monitor_group:
        raise ValueError("Removing the sensing branch did not separate the two expected groups")
    for row in contacts:
        other = row["other_uuid"]
        if row["other_kind"] == "fixed" and other in monitor_group:
            row["group"] = "monitor"
        elif row["other_kind"] == "fixed" and other in load_group:
            row["group"] = "load"
        else:
            row["group"] = row["other_kind"]
    unexpected = [
        row for row in contacts
        if row["group"] != "monitor" and row["other_uuid"] != uid(tap)
        and not row.get("isolated_inside_via") and row["outside_connector_land_mm2"] > 1e-6
    ]
    direct = [row for row in contacts if row["other_uuid"] == uid(tap) and row["overlap_mm2"] > 0.001]
    return {
        "board_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "net": net,
        "connector": "E_J3:1",
        "monitor": "M_R7:1",
        "kicad": pcbnew.GetBuildVersion(),
        "opens_with_branch": before,
        "opens_with_branch_removed": after,
        "contacts": contacts,
        "direct_connector_land_contacts": len(direct),
        "isolated_pours_inside_vias": isolated,
        "unintended_contacts_outside_load_land": unexpected,
        "passed": bool(direct) and not unexpected,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("route", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = verify(args.board, json.loads(args.route.read_text()))
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    if not result["passed"]:
        raise SystemExit("The sensing branch has an unintended contact or lacks its connector contact")
