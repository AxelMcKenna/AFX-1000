"""Measure the actual saved In1 and back ground in the ES9292QPRO reservation.

Run with KiCad 10 Python bindings, kicad-cli and Shapely 2.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree

import pcbnew as pcb
from shapely import LineString, Point, Polygon, box, union_all

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "native-routes-136"
BACK = "a2cde10d-d970-4197-8046-6430ccce43de"
WINDOW = box(84, 64, 100, 80)
# Nominal body about the center of the reserved window, for measurement only.
# ESS v0.1, p. 183. This is not a land pattern or a placement decision.
BODY = box(88.5, 68.5, 95.5, 75.5)
PLANE = "6b80ed89-6506-549f-aebc-5dc2c7c0cf79"
RESERVATION = "b5770791-0c62-4f89-b2aa-6ed59a4450d1"
INNER = "9b01529e-1ecd-4969-a2a1-53c51613463d"


def points(line):
    return [(p.x / 1e6, p.y / 1e6) for p in line.CPoints()]


def inspect(folder):
    path = folder / "signal_main.kicad_pcb"
    board = pcb.LoadBoard(str(path))
    zones = {z.m_Uuid.AsString(): z for z in board.Zones()}
    plane = zones[PLANE]
    assert plane.GetNetname() == "LINK_AGND"
    def filled(zone, layer):
        fills = zone.GetFilledPolysList(layer)
        return union_all([
            Polygon(points(fills.COutline(i)), [
                points(fills.CHole(i, j)) for j in range(fills.HoleCount(i))
            ]).buffer(0)
            for i in range(fills.OutlineCount())
        ])

    copper = filled(plane, pcb.In1_Cu)
    back = union_all([filled(z, pcb.B_Cu) for z in zones.values()
                      if z.IsOnLayer(pcb.B_Cu) and z.GetNetname() == "LINK_AGND"])
    if folder == HERE:
        assert zones[BACK].GetNetname() == "LINK_AGND"
        back = filled(zones[BACK], pcb.B_Cu)
        assert back.geom_type == "Polygon" and back.covers(BODY)
    reference = union_all([filled(z, pcb.In4_Cu) for z in zones.values()
                           if z.IsOnLayer(pcb.In4_Cu) and z.GetNetname() == "LINK_AGND"])
    if folder == HERE:
        assert reference.covers(BODY)
    bridges = []
    body_crossings = set()
    restrictions = {}
    for key in (RESERVATION, INNER):
        if key not in zones:
            continue
        rule = zones[key]
        assert Polygon(points(rule.Outline().Outline(0))).equals(WINDOW)
        assert rule.GetDoNotAllowTracks() and rule.GetDoNotAllowVias()
        assert rule.GetDoNotAllowPads() and rule.GetDoNotAllowFootprints()
        for layer in rule.GetLayerSet().Seq():
            restrictions[board.GetLayerName(layer)] = rule.GetDoNotAllowZoneFills()
    crossings = set()
    routes = {}
    for item in board.GetTracks():
        via = isinstance(item, pcb.PCB_VIA)
        width = item.GetWidth(pcb.F_Cu) if via else item.GetWidth()
        coords = [tuple(item.GetStart()), tuple(item.GetEnd())]
        layer = board.GetLayerName(item.GetLayer())
        routes[item.m_Uuid.AsString()] = (
            item.GetNetname(), coords, layer, width, item.GetDrillValue() if via else None
        )
        if via and item.GetNetname() == "LINK_AGND":
            xy = tuple(x / 1e6 for x in coords[0])
            if back.covers(Point(xy)) and copper.covers(Point(xy)):
                assert item.IsOnLayer(pcb.B_Cu) and item.IsOnLayer(pcb.In1_Cu)
                bridges.append(xy)
        if not via:
            line = LineString([(x / 1e6, y / 1e6) for x, y in coords])
            if line.distance(BODY) < width / 2e6:
                body_crossings.add((layer, item.GetNetname()))
            if line.distance(WINDOW) < width / 2e6:
                crossings.add((layer, item.GetNetname()))
    footprints = {
        f.GetReference(): (tuple(f.GetPosition()), f.GetLayer(), f.GetOrientationDegrees())
        for f in board.GetFootprints()
    }
    assert "A_U201" not in footprints
    return routes, footprints, reference, {
        "In4_AGND_mm2": round(reference.intersection(WINDOW).area, 6),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "back_AGND_mm2": round(back.intersection(WINDOW).area, 6),
        "back_covers_body": bool(back.covers(BODY)),
        "back_to_In1_AGND_vias_mm": sorted(bridges),
        "body_crossings": sorted(body_crossings),
        "In1_AGND_mm2": round(copper.intersection(WINDOW).area, 6),
        "reservation_fully_covered": bool(copper.covers(WINDOW)),
        "centered_body_covered": bool(copper.covers(BODY)),
        "body_to_nearest_void_mm": round(BODY.distance(copper.boundary), 6) if copper.covers(BODY) else None,
        "pour_prohibited": restrictions,
        "existing_inner_crossings": sorted(crossings),
    }


def check_codec():
    expected = json.loads((OLD.parent / "native-routes-135" / "unplaced.json").read_text())["A_U201"]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "signal.xml"
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                        "-o", str(path), str(HERE / "signal_main.kicad_sch")], check=True,
                       stdout=subprocess.DEVNULL)
        root = ElementTree.parse(path)
    connected, nc = {}, set()
    for net in root.findall("./nets/net"):
        for node in net.findall("node[@ref='A_U201']"):
            pin = node.get("pin")
            if "no_connect" in node.get("pintype", ""):
                nc.add(pin)
            else:
                connected[pin] = net.get("name")
    assert connected == expected["connected"] and nc == set(expected["no_connect"])
    assert not nc.intersection(connected) and len(nc) + len(connected) == 49
    return {"assigned": len(connected), "nets": len(set(connected.values())),
            "no_connect": len(nc), "placed": False}


def verify_paths(items, record, phase, reference):
    ids = set(record["removed" if phase == "before" else "added"])
    checks = {}
    for path in record["paths"]:
        pts = path[phase]
        net = path["net"]
        for a, b in zip(pts, pts[1:]):
            coords = [tuple(round(v * 1e6) for v in point) for point in (a, b)]
            matches = [key for key in ids if items[key] == (net, coords, path["layer"], 200000, None)]
            assert len(matches) == 1, (net, coords)
            ids.remove(matches[0])
        line = LineString(pts)
        gap = line.difference(reference)
        checks[net] = {
            "length_mm": round(line.length, 6),
            "copper_to_body_mm": round(max(0, line.distance(BODY) - .1), 6),
            "centerline_outside_In4_ground_mm": round(gap.length, 6),
            "inside_window_outside_In4_ground_mm": round(gap.intersection(WINDOW).length, 6),
        }
        assert path["before"][0] == path["after"][0]
        assert path["before"][-1] == path["after"][-1]
    assert not ids
    return checks


def main():
    tracks, poses, ref, before = inspect(OLD)
    new_tracks, new_poses, new_ref, after = inspect(HERE)
    record = json.loads((HERE / "reroutes.json").read_text())
    assert poses == new_poses
    assert set(tracks) - set(new_tracks) == set(record["removed"])
    assert set(new_tracks) - set(tracks) == set(record["added"])
    kept = tracks.keys() & new_tracks.keys()
    assert all(tracks[k] == new_tracks[k] for k in kept)
    before["paths"] = verify_paths(tracks, record, "before", ref)
    after["paths"] = verify_paths(new_tracks, record, "after", new_ref)
    assert len(before["body_crossings"]) == 3 and not after["body_crossings"]
    assert all(row["copper_to_body_mm"] > 1 for row in after["paths"].values())
    assert all(row["inside_window_outside_In4_ground_mm"] == 0 for row in after["paths"].values())
    assert before["pour_prohibited"] == {"F.Cu": True, "B.Cu": True, "In1.Cu": False, "In2.Cu": True}
    assert after["pour_prohibited"] == {**before["pour_prohibited"], "B.Cu": False}
    assert before["In1_AGND_mm2"] == after["In1_AGND_mm2"] and after["centered_body_covered"]
    assert after["In1_AGND_mm2"] >= 255.8 and after["body_to_nearest_void_mm"] >= 4.34
    assert before["back_AGND_mm2"] == 0 and after["back_covers_body"]
    assert after["back_to_In1_AGND_vias_mm"] == [(83.65, 73.40625), (88.210917, 63.19847)]
    print(json.dumps({"parent": before, "candidate": after, "unchanged_poses": len(poses),
                      "unchanged_tracks_and_vias": len(kept), "A_U201": check_codec()}, indent=2))


if __name__ == "__main__":
    main()
