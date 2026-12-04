"""Check the In5 ground regions alongside the PRE_ANALOG_OK trace in native KiCad copper."""

import argparse
from pathlib import Path

import pcbnew
from shapely import LineString, Point, Polygon, get_parts, union_all

from hardware.fabrication.capture_partial_board import polygons


def shape(native):
    return union_all([Polygon(row["outer"], row["holes"]).buffer(0) for row in polygons(native)])


def ground(board, layer):
    metal = [shape(zone.GetFilledPolysList(layer)) for zone in board.Zones()
             if zone.IsOnLayer(layer) and not zone.GetIsRuleArea() and zone.GetNetname() == "PWR_AGND"]
    return sorted(get_parts(union_all(metal)), key=lambda region: -region.area)


def item_metal(item, layer):
    native = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(native, layer, 0, 1000, pcbnew.ERROR_OUTSIDE)
    native.Simplify()
    return shape(native)


def xy(point):
    return point.x / 1e6, point.y / 1e6


def check(parent_path, candidate_path):
    parent, board = (pcbnew.LoadBoard(str(path)) for path in (parent_path, candidate_path))
    layer = board.GetLayerID("In5.Cu")
    before, after = ground(parent, layer), ground(board, layer)
    assert (len(before), len(after)) == (11, 12)
    descendants = [[new for new in after if old.intersection(new).area > .001] for old in before]
    assert all(descendants) and sum(map(len, descendants)) == len(after)
    branches, = [children for children in descendants if len(children) > 1]
    assert len(branches) == 2

    adjacent = {board.GetLayerID(name) for name in ("In4.Cu", "In6.Cu")}
    tracks = list(board.GetTracks())
    for track in tracks:
        if track.GetClass() != "PCB_TRACK" or track.GetLayer() not in adjacent:
            continue
        metal = item_metal(track, track.GetLayer())
        assert not all(metal.intersection(region).area > .001 for region in branches), track.m_Uuid.AsString()

    route = union_all([LineString([xy(track.GetStart()), xy(track.GetEnd())]) for track in tracks
                       if track.GetClass() == "PCB_TRACK" and track.GetLayer() == layer
                       and track.GetNetname() == "/M_rail_monitor/PRE_ANALOG_OK"])
    assert not route.is_empty
    refs = {board.GetLayerID(name): ground(board, board.GetLayerID(name))[0] for name in ("In1.Cu", "In6.Cu")}
    contacts = [track for track in tracks if track.GetClass() == "PCB_VIA"]
    contacts.extend(pad for fp in board.GetFootprints() for pad in fp.Pads())
    counts = []
    for region in branches:
        distances = []
        for part in contacts:
            if part.GetNetname() != "PWR_AGND" or not all(part.IsOnLayer(side) for side in [layer, *refs]):
                continue
            center = Point(xy(part.GetPosition()))
            if region.distance(center) > .65 or region.intersection(item_metal(part, layer)).area <= .009:
                continue
            if all(main.intersection(item_metal(part, side)).area > .02 for side, main in refs.items()):
                distances.append(route.distance(center))
        assert distances and min(distances) < 2
        counts.append(len(distances))
        print(f"{region.area:.2f} mm², {len(distances)} bonds, nearest {min(distances):.2f} mm")
    assert sorted(counts) == [2, 58]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    check(args.parent, args.candidate)
