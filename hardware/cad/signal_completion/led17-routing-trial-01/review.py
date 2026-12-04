"""Measure a proposed LED_17 path against the unchanged revision 127 board."""

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import pcbnew
from hardware.fabrication.capture_partial_board import polygons
from shapely import LineString, Point, Polygon, box, union_all

REFERENCE = {
    "F.Cu": "In1.Cu",
    "In2.Cu": "In1.Cu",
    "In3.Cu": "In4.Cu",
    "In5.Cu": "In6.Cu",
    "B.Cu": "In6.Cu",
}
GROUND = "LINK_AGND"


def geometry(poly):
    return union_all(
        [Polygon(path["outer"], path["holes"]).buffer(0) for path in polygons(poly)]
    )


def item_shape(item, layer):
    poly = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(poly, layer, 0, 1000, pcbnew.ERROR_OUTSIDE)
    poly.Simplify()
    return geometry(poly)


def point(position):
    return Point(position.x / 1e6, position.y / 1e6)


def bounds(item):
    b = item.GetBoundingBox()
    return box(
        b.GetLeft() / 1e6, b.GetTop() / 1e6, b.GetRight() / 1e6, b.GetBottom() / 1e6
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    route = json.loads(Path(__file__).with_name("route.json").read_text())
    board_hash = hashlib.sha256(args.board.read_bytes()).hexdigest()
    assert board_hash == route["board_sha256"]
    board = pcbnew.LoadBoard(str(args.board))
    layers = {
        board.GetLayerName(layer_id): layer_id
        for layer_id in board.GetEnabledLayers().CuStack()
    }
    paths = [(path["layer"], LineString(path["points_mm"])) for path in route["paths"]]
    via_points = [Point(path.coords[-1]) for _, path in paths[:-1]]
    for via, (_, path) in zip(via_points, paths[1:]):
        assert via.equals(Point(path.coords[0]))
    limits = board.GetDesignSettings()
    clearance = limits.m_MinClearance / 1e6
    width = route["track_width_mm"]
    diameter = route["via_diameter_mm"]
    drill = route["via_drill_mm"]
    assert width >= limits.m_TrackMinWidth / 1e6
    assert drill >= limits.m_MinThroughDrill / 1e6
    assert (diameter - drill) / 2 >= limits.m_ViasMinAnnularWidth / 1e6
    via_metal = union_all([v.buffer(diameter / 2, quad_segs=32) for v in via_points])
    corridors = {
        layer_name: union_all(
            [
                path.buffer(width / 2, quad_segs=32)
                for key, path in paths
                if key == layer_name
            ]
        )
        for layer_name in layers
    }
    trial = {
        layer_name: via_metal.union(corridors[layer_name]) for layer_name in layers
    }
    zone_shapes = defaultdict(list)
    keepouts = []
    for zone_item in board.Zones():
        for layer_name, layer_id in layers.items():
            if not zone_item.IsOnLayer(layer_id):
                continue
            if zone_item.GetIsRuleArea():
                shape = geometry(zone_item.Outline())
                if (
                    zone_item.GetDoNotAllowTracks()
                    and corridors[layer_name].intersects(shape)
                ) or (zone_item.GetDoNotAllowVias() and via_metal.intersects(shape)):
                    keepouts.append([layer_name, zone_item.m_Uuid.AsString()])
            elif zone_item.GetNetname() in (GROUND, "D__5V_DIG"):
                zone_shapes[layer_name, zone_item.GetNetname()].append(
                    geometry(zone_item.GetFilledPolysList(layer_id))
                )
    zone = {key: union_all(gs) for key, gs in zone_shapes.items()}
    destination = board.FindFootprintByReference(
        route["destination"][0]
    ).FindPadByNumber(route["destination"][1])
    source = board.FindFootprintByReference(route["source"][0]).FindPadByNumber(
        route["source"][1]
    )
    assert source.GetNetname() == destination.GetNetname() == route["net"]
    assert point(source.GetPosition()).equals(Point(paths[0][1].coords[0]))
    assert point(destination.GetPosition()).equals(Point(paths[-1][1].coords[-1]))
    stitch = Point(route["proposed_ground_stitch_mm"])
    stitch_metal = stitch.buffer(diameter / 2, quad_segs=32)
    board_outline = pcbnew.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(board_outline, False)
    outline = geometry(board_outline)
    proposed = union_all([*trial.values(), stitch_metal])
    edge_gap = proposed.distance(outline.boundary)
    assert outline.covers(proposed) and edge_gap >= limits.m_CopperEdgeClearance / 1e6
    stitch_gaps = []
    stitch_keepouts = []
    for zone_item in board.Zones():
        if (
            zone_item.GetIsRuleArea()
            and zone_item.GetDoNotAllowVias()
            and stitch_metal.intersects(geometry(zone_item.Outline()))
        ):
            stitch_keepouts.append(zone_item.m_Uuid.AsString())
    stitch_refs = {
        layer_name: round(stitch_metal.difference(zone[layer_name, GROUND]).area, 6)
        for layer_name in ("In1.Cu", "In6.Cu")
    }
    assert all(a == 0 for a in stitch_refs.values())
    assert (
        not stitch_keepouts
        and min(shape.distance(stitch_metal) for shape in trial.values()) >= clearance
    )
    omissions = union_all([v.buffer(diameter / 2 + 0.25) for v in via_points])
    coverage = []
    for layer_name, path in paths:
        pl = REFERENCE[layer_name]
        dest_land = item_shape(destination, layers[pl]).buffer(0.25)
        reference = zone[pl, GROUND].union(omissions).union(dest_land)
        coverage.append(
            {
                "layer": layer_name,
                "length_mm": round(path.length, 6),
                "uncovered_centerline_mm": round(path.difference(reference).length, 6),
                "uncovered_area_mm2": round(
                    path.buffer(width / 2).difference(reference).area, 6
                ),
            }
        )
    conflicts = []
    nearby = defaultdict(list)
    local = union_all(list(trial.values())).envelope.buffer(12)
    items = list(board.GetTracks()) + [
        path for f in board.GetFootprints() for path in f.Pads()
    ]
    for item in items:
        bbox = bounds(item)
        if not local.intersects(bbox):
            continue
        for layer_name, layer_id in layers.items():
            if not item.IsOnLayer(layer_id):
                continue
            if (
                item.GetNetname() == GROUND
                and item.GetClass() in ("PAD", "PCB_VIA")
                and layer_name in REFERENCE.values()
                and any(point(item.GetPosition()).distance(v) < 12 for v in via_points)
                and item_shape(item, layer_id)
                .intersection(zone[layer_name, GROUND])
                .area
                > 0.01
            ):
                nearby[
                    item.m_Uuid.AsString(), point(item.GetPosition()).coords[0]
                ].append(layer_name)
            if item.GetNetname() != GROUND and bbox.distance(stitch_metal) < 1:
                stitch_gaps.append(stitch_metal.distance(item_shape(item, layer_id)))
            if (
                item.GetNetname() == route["net"]
                or bbox.distance(trial[layer_name]) >= clearance
            ):
                continue
            gap = trial[layer_name].distance(item_shape(item, layer_id))
            if gap < clearance:
                conflicts.append(
                    {
                        "net": item.GetNetname(),
                        "layer": layer_name,
                        "kind": item.GetClass(),
                        "uuid": item.m_Uuid.AsString(),
                        "gap_mm": round(gap, 6),
                    }
                )
    bonds = []
    for j, v in enumerate(via_points):
        refs = {REFERENCE[paths[key][0]] for key in [j, j + 1]}
        distances = [
            v.distance(Point(xy))
            for (_, xy), reference_layers in nearby.items()
            if refs.issubset(reference_layers)
        ]
        bonds.append(
            {
                "at_mm": list(v.coords[0]),
                "references": sorted(refs),
                "nearest_existing_bond_mm": round(min(distances), 6)
                if distances
                else None,
                "nearest_with_proposed_stitch_mm": round(
                    min(distances + [v.distance(stitch)]), 6
                ),
            }
        )
    assert min(stitch_gaps) >= clearance
    result = {
        "minimum_copper_edge_clearance_mm": round(edge_gap, 6),
        "proposed_ground_stitch": {
            "at_mm": list(stitch.coords[0]),
            "minimum_existing_foreign_copper_gap_mm": round(min(stitch_gaps), 6),
            "uncovered_annulus_outline_mm2": stitch_refs,
            "rule_area_conflicts": stitch_keepouts,
        },
        "board_sha256": board_hash,
        "track_width_mm": width,
        "via_drill_mm": drill,
        "via_diameter_mm": diameter,
        "clearance_mm": clearance,
        "paths": coverage,
        "ground_bonds": bonds,
        "foreign_copper_conflicts": sorted(
            conflicts, key=lambda r: (r["uuid"], r["layer"])
        ),
        "rule_area_conflicts": sorted(keepouts),
        "supply_overlap_mm2": {
            layer_name: round(trial[layer_name].intersection(zone_item).area, 6)
            for (layer_name, n), zone_item in zone.items()
            if n == "D__5V_DIG"
        },
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    assert not keepouts and all(r["uncovered_area_mm2"] == 0 for r in coverage)
    assert {r["net"] for r in conflicts} == {"/D_CONTROLS/CONTROL_11"}


if __name__ == "__main__":
    main()
