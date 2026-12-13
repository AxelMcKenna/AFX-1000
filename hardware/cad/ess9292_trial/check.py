"""Read-only S06 overlay and isolated KiCad 10 footprint check."""

import json
import os
import subprocess
import sys
import tempfile
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree

import footprint as f
import pcbnew as pcb
import shapely as sh

HERE = f.HERE
SIGNAL = HERE.parent / "engineering-06/signal"
BOARD = SIGNAL / "signal_main.kicad_pcb"
EXPECTED = HERE.parent / "signal_completion/native-routes-135/unplaced.json"
sys.path.insert(0, str(HERE.parent / "power_completion"))
from check_feed_corridors import obstacles, pad_shape, polygons, xy  # noqa: E402
from check_supply_planes import fill  # noqa: E402


def netlist(tmp):
    xml = tmp / "signal.xml"
    subprocess.run(
        [
            "kicad-cli",
            "sch",
            "export",
            "netlist",
            "--format",
            "kicadxml",
            "-o",
            str(xml),
            str(SIGNAL / "signal_main.kicad_sch"),
        ],
        check=True,
    )
    tree = ElementTree.parse(xml)
    ref = tree.find("./components/comp[@ref='A_U201']")
    assert ref.findtext("value") == "ES9292QPRO"
    pins = {}
    for net in tree.findall("./nets/net"):
        for p in net.findall("node[@ref='A_U201']"):
            n = int(p.get("pin"))
            assert n not in pins
            pins[n] = (p.get("pinfunction"), None if "no_connect" in p.get("pintype") else net.get("name"))
    expected = json.loads(EXPECTED.read_text())["A_U201"]
    assert set(pins) == set(range(1, 50))
    assert {str(i): net for i, (_, net) in pins.items() if net} == expected["connected"]
    assert {str(i) for i, (_, net) in pins.items() if not net} == set(expected["no_connect"])
    assert pins[49][1] == pins[29][1] == "LINK_AGND"
    source = Path(
        os.getenv(
            "ESS_CONTRACT", HERE.parents[1] / "electronics/converter/package_review/source-contract.json"
        )
    )
    contract = json.loads(source.read_text())
    assert contract["source"]["sha256"] == "b55c7a68eb03752743d3e6adba73be71f4d5bb75fef9d5b11f1b004d12d4cb81"
    for n, (fn, _) in pins.items():
        prefix = contract["pin_names"][str(n)] if n != 49 else "PAD_DGND"
        assert fn.startswith(prefix + "_") and fn.endswith("_" + str(n)), (n, prefix, fn)
    return dict(sorted(pins.items()))


def isolated(tmp):
    # Temporary board, one distinct net per terminal to check even same-net spacings.
    pro = json.loads((SIGNAL / "signal_main.kicad_pro").read_text())
    pro["meta"]["filename"] = "test.kicad_pro"
    (tmp / "test.kicad_pro").write_text(json.dumps(pro))
    (tmp / "fp-lib-table").write_text(
        f'(fp_lib_table (version 7) (lib (name "Trial")(type "KiCad")(uri "{f.LIB}")(options "")(descr "")))'
    )
    path = tmp / "test.kicad_pcb"
    b = pcb.NewBoard(str(path))
    fp = pcb.FootprintLoad(str(f.LIB), f.NAME)
    fp.SetFPID(pcb.LIB_ID("Trial", f.NAME))
    b.Add(fp)
    fp.SetPosition(pcb.VECTOR2I_MM(50, 50))
    fp.SetReference("U1")
    fp.SetValue(f.NAME)
    for pad in fp.Pads():
        if pad.GetNumber():
            net = pcb.NETINFO_ITEM(b, "TEST_" + pad.GetNumber())
            b.Add(net)
            pad.SetNet(net)
    thermal = fp.FindPadByNumber("49").GetNet()
    for x, y in f.via_sites():
        via = pcb.PCB_VIA(b)
        via.SetPosition(pcb.VECTOR2I_MM(50, 50) + pcb.VECTOR2I_MM(x, y))
        via.SetDrill(pcb.FromMM(f.DRILL))
        via.SetWidth(pcb.FromMM(f.RING_OD))
        via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
        via.SetNet(thermal)
        b.Add(via)
    back = pcb.ZONE(b)
    back.SetLayer(pcb.B_Cu)
    back.SetNet(thermal)
    back.SetPadConnection(pcb.ZONE_CONNECTION_FULL)
    for x, y in [(44, 44), (56, 44), (56, 56), (44, 56)]:
        back.AppendCorner(pcb.VECTOR2I_MM(x, y), -1)
    b.Add(back)
    edge = pcb.PCB_SHAPE(b)
    edge.SetShape(pcb.SHAPE_T_RECT)
    edge.SetLayer(pcb.Edge_Cuts)
    edge.SetStart(pcb.VECTOR2I_MM(40, 40))
    edge.SetEnd(pcb.VECTOR2I_MM(60, 60))
    edge.SetWidth(pcb.FromMM(0.05))
    b.Add(edge)
    pcb.SaveBoard(str(path), b)
    (tmp / "test.kicad_pro").write_text(json.dumps(pro))
    subprocess.run(
        [
            "kicad-cli",
            "pcb",
            "drc",
            "--refill-zones",
            "--save-board",
            "--severity-all",
            "--format",
            "json",
            "-o",
            "report.json",
            path.name,
        ],
        cwd=tmp,
        check=True,
    )
    report = json.loads((tmp / "report.json").read_text())
    for key in ("violations", "unconnected_items", "ignored_checks"):
        assert report[key] == [], (key, report[key][:3])
    saved = pcb.LoadBoard(str(path))
    vias = list(saved.GetTracks())
    assert len(vias) == 9
    ground = fill(saved, "TEST_49", pcb.B_Cu)
    for via in vias:
        assert via.GetNetname() == "TEST_49" and via.GetDrillValue() == pcb.FromMM(f.DRILL)
        xy_mm = sh.Point(xy(via.GetPosition()))
        assert ground.covers(xy_mm) and xy_mm.distance(ground.boundary) > f.RING_OD / 2
    return {
        key: report[key] for key in ("kicad_version", "violations", "unconnected_items", "ignored_checks")
    }


def overlay(pins):
    board = pcb.LoadBoard(str(BOARD))
    assert not board.FindFootprintByReference("A_U201")
    body = sh.box(88.5, 68.5, 95.5, 75.5)
    reserve = sh.box(84, 64, 100, 80)
    rules = [
        z
        for z in board.Zones()
        if z.GetIsRuleArea() and any(p.equals(reserve) for p in polygons(z.Outline()))
    ]
    assert len(rules) == 2 and all(
        z.GetDoNotAllowFootprints() and z.GetDoNotAllowVias() and z.GetDoNotAllowPads() for z in rules
    )
    fp = pcb.FootprintLoad(str(f.LIB), f.NAME)
    fp.SetPosition(pcb.VECTOR2I_MM(92, 72))
    copper = {int(p.GetNumber()): pad_shape(p) for p in fp.Pads() if p.GetNumber()}
    assert set(copper) == set(pins)
    assert reserve.contains(sh.box(87.8, 67.8, 96.2, 76.2))
    for n, x, y, w, h in f.pads():
        assert all(
            abs(a - b) < 0.005
            for a, b in zip(
                copper[n].bounds, (92 + x - w / 2, 72 + y - h / 2, 92 + x + w / 2, 72 + y + h / 2)
            )
        )
    gaps = [a.distance(b) for a, b in combinations(copper.values(), 2)]
    assert min(gaps) >= 0.25 - 1e-6, min(gaps)
    paste = sh.union_all([pad_shape(p) for p in fp.Pads() if not p.GetNumber()])
    assert len(paste.geoms) == 16 and copper[49].contains(paste)
    # Fixed pads and tracks only. Zone clearances must be recomputed after placement.
    front = []
    through = []
    for item, shape in obstacles(board):
        if isinstance(item, pcb.ZONE) or shape.distance(reserve) > 10:
            continue
        if isinstance(item, pcb.PAD) and not any(
            item.IsOnLayer(k) for k in board.GetEnabledLayers().CuStack()
        ):
            continue
        if item.IsOnLayer(pcb.F_Cu):
            front.append(shape)
        if item.GetNetname() != "LINK_AGND":
            through.append(shape)
    fixed = sh.union_all(front)
    non_ground = sh.union_all(through)
    gap = min(p.distance(fixed) for p in copper.values())
    via_centers = sh.MultiPoint([(92 + x, 72 + y) for x, y in f.via_sites()])
    vg = via_centers.distance(non_ground) - f.RING_OD / 2
    assert gap >= 0.20 and vg >= 0.20
    layers = {}
    for layer in [pcb.In1_Cu, pcb.B_Cu]:
        ground = fill(board, "LINK_AGND", layer)
        layers[board.GetLayerName(layer)] = bool(ground.covers(body))
    # Direct distances to the three on-board source resistors in each possible orientation.
    links = {31: "A_R214", 32: "A_R215", 33: "A_R216"}
    scores = {}
    for deg in [0, 90, 180, 270]:
        fp.SetOrientationDegrees(deg)
        distances = {}
        for n, ref in links.items():
            (target,) = [
                p for p in board.FindFootprintByReference(ref).Pads() if p.GetNetname() == pins[n][1]
            ]
            src = fp.FindPadByNumber(str(n))
            d = sh.Point(xy(src.GetPosition())).distance(sh.Point(xy(target.GetPosition())))
            distances[ref] = round(d, 4)
        scores[str(deg)] = distances
    return dict(
        minimum_land_gap_mm=round(min(gaps), 5),
        center_mm=[92, 72],
        keepouts_intact=len(rules),
        land_to_fixed_front_mm=round(gap, 4),
        via_annulus_to_fixed_non_ground_mm=round(vg, 4),
        saved_ground_covers_body=layers,
        drill_edge_to_paste_mm=round(via_centers.distance(paste) - f.DRILL / 2, 4),
        source_resistor_distances_mm_by_kicad_angle=scores,
    )


def check():
    assert f.MOD.read_text() == f.module()
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        pins = netlist(tmp)
        drc = isolated(tmp)
    report = dict(
        status="UNVERIFIED ES9291Q proxy geometry. Do not fabricate.",
        s06_sha256=sha256(BOARD.read_bytes()).hexdigest(),
        footprint_sha256=sha256(f.MOD.read_bytes()).hexdigest(),
        isolated_footprint_drc=drc,
        s06_overlay=overlay(pins),
        schematic_pins=pins,
    )
    return json.dumps(report, indent=2) + "\n"


if __name__ == "__main__":
    result = check()
    path = HERE / "review.json"
    if sys.argv[1:] == ["--write"]:
        path.write_text(result)
    elif result != path.read_text():
        raise SystemExit("Trial results changed")
    print("S06 overlay, pin mapping and isolated DRC passed")
