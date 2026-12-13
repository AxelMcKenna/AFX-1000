"""Measure the actual saved In1 ground in the ES9292QPRO reservation.

Run with KiCad 10 Python bindings, kicad-cli and Shapely 2.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree

import pcbnew as pcb
from shapely import LineString, Polygon, box, union_all

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "native-routes-135"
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
    fills = plane.GetFilledPolysList(pcb.In1_Cu)
    copper = union_all([
        Polygon(points(fills.COutline(i)), [
            points(fills.CHole(i, j)) for j in range(fills.HoleCount(i))
        ]).buffer(0)
        for i in range(fills.OutlineCount())
    ])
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
        if not via:
            line = LineString([(x / 1e6, y / 1e6) for x, y in coords])
            if line.distance(WINDOW) < width / 2e6:
                crossings.add((layer, item.GetNetname()))
    footprints = {
        f.GetReference(): (tuple(f.GetPosition()), f.GetLayer(), f.GetOrientationDegrees())
        for f in board.GetFootprints()
    }
    assert "A_U201" not in footprints
    return routes, footprints, {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "In1_AGND_mm2": round(copper.intersection(WINDOW).area, 6),
        "reservation_fully_covered": bool(copper.covers(WINDOW)),
        "centered_body_covered": bool(copper.covers(BODY)),
        "body_to_nearest_void_mm": round(BODY.distance(copper.boundary), 6) if copper.covers(BODY) else None,
        "pour_prohibited": restrictions,
        "existing_inner_crossings": sorted(crossings),
    }


def check_codec():
    expected = json.loads((OLD / "unplaced.json").read_text())["A_U201"]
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


def main():
    tracks, poses, before = inspect(OLD)
    new_tracks, new_poses, after = inspect(HERE)
    assert tracks == new_tracks and poses == new_poses
    assert before["pour_prohibited"] == dict.fromkeys(["F.Cu", "B.Cu", "In1.Cu", "In2.Cu"], True)
    assert after["pour_prohibited"] == {**before["pour_prohibited"], "In1.Cu": False}
    assert before["In1_AGND_mm2"] == 0 and after["centered_body_covered"]
    assert after["In1_AGND_mm2"] >= 255.8 and after["body_to_nearest_void_mm"] >= 4.34
    print(json.dumps({"parent": before, "candidate": after, "unchanged_poses": len(poses),
                      "unchanged_tracks_and_vias": len(tracks), "A_U201": check_codec()}, indent=2))


if __name__ == "__main__":
    main()
