"""Check the rejected three-control reroute together with the LED_17 trial."""

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import pcbnew
from shapely import LineString, Point, union_all

from review import GROUND, bounds, item_shape


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    path = Path(__file__).parent
    proposal = json.loads((path / "control-recovery-rejected.json").read_text())
    led = json.loads((path / "route.json").read_text())
    digest = hashlib.sha256(args.board.read_bytes()).hexdigest()
    assert digest == proposal["board_sha256"] == led["board_sha256"]
    board = pcbnew.LoadBoard(str(args.board))
    tracks = {item.m_Uuid.AsString(): item for item in board.GetTracks()}
    removed = set(proposal["removed"])
    assert removed.issubset(tracks)
    copper = defaultdict(lambda: defaultdict(list))
    layers = {board.GetLayerName(i): i for i in board.GetEnabledLayers().CuStack()}
    led_paths = [
        {
            "net": led["net"],
            "layer": p["layer"],
            "points": p["points_mm"],
            "width": led["track_width_mm"],
        }
        for p in led["paths"]
    ]
    for run in [*proposal["routes"], *led_paths]:
        copper[run["layer"]][run["net"]].append(
            LineString(run["points"]).buffer(run["width"] / 2, quad_segs=32)
        )
    led_vias = [
        {"net": led["net"], "at": p["points_mm"][-1]} for p in led["paths"][:-1]
    ]
    stitch = {"net": GROUND, "at": led["proposed_ground_stitch_mm"]}
    for via in [*proposal["vias"], *led_vias, stitch]:
        for layer_name in layers:
            copper[layer_name][via["net"]].append(
                Point(via["at"]).buffer(led["via_diameter_mm"] / 2, quad_segs=32)
            )
    metal = {
        layer: {net: union_all(shapes) for net, shapes in nets.items()}
        for layer, nets in copper.items()
    }
    clearance = board.GetDesignSettings().m_MinClearance / 1e6
    pair_conflicts = []
    for layer, nets in metal.items():
        keys = sorted(nets)
        for index, net in enumerate(keys):
            for other in keys[:index]:
                gap = nets[net].distance(nets[other])
                if gap < clearance:
                    pair_conflicts.append([layer, net, other, round(gap, 6)])
    items = [
        *(t for uid, t in tracks.items() if uid not in removed),
        *(pad for f in board.GetFootprints() for pad in f.Pads()),
    ]
    region = union_all(
        [g for nets in metal.values() for g in nets.values()]
    ).envelope.buffer(1)
    conflicts = []
    for item in items:
        bbox = bounds(item)
        if not bbox.intersects(region):
            continue
        for layer, layer_id in layers.items():
            if not item.IsOnLayer(layer_id):
                continue
            for net, g in metal[layer].items():
                if net == item.GetNetname() or g.distance(bbox) >= clearance:
                    continue
                shape = item_shape(item, layer_id)
                gap = g.distance(shape)
                if gap >= clearance:
                    continue
                entry = dict(
                    layer=layer,
                    proposed_net=net,
                    retained_net=item.GetNetname(),
                    uuid=item.m_Uuid.AsString(),
                    kind=item.GetClass(),
                    gap_mm=round(gap, 6),
                    overlap_mm2=round(g.intersection(shape).area, 6),
                )
                if item.GetClass() == "PAD":
                    entry.update(
                        footprint=item.GetParentFootprint().GetReference(),
                        pin=item.GetNumber(),
                    )
                conflicts.append(entry)
    result = {
        "board_sha256": digest,
        "replaced_existing_items": len(removed),
        "project_clearance_mm": clearance,
        "conflicts_between_proposed_nets": pair_conflicts,
        "conflicts_with_retained_copper": conflicts,
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    assert not pair_conflicts and len(conflicts) == 1
    hit = conflicts[0]
    assert (hit["proposed_net"], hit["footprint"], hit["pin"], hit["layer"]) == (
        "/D_CONTROLS/CONTROL_09",
        "D_U3001",
        "33",
        "F.Cu",
    )


if __name__ == "__main__":
    main()
