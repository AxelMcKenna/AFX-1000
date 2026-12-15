"""Make C45B S2 from C45 S2, with extra access to the PH plug and boost module."""

from pathlib import Path

import pcbnew as k

BASE = Path(__file__).resolve().parent


def pt(x, y):
    return k.VECTOR2I(round(x * 1e6), round(y * 1e6))


def route(target):
    b = k.LoadBoard(str(BASE / "c45/power/power.kicad_pcb"))
    for ref, xy in [("C7", (86.25, 18)), ("J24", (90, 46))]:
        b.FindFootprintByReference(ref).SetPosition(pt(*xy))
    labels = {
        ("C7", 86, 13.8): (86.25, 14.8),
        ("GND", 88, 21): (91.25, 20.54),
        ("+ 24V", 88, 23): (90.5, 23.08),
        ("1", 92.9, 42): (87, 46),
        ("J24", 87, 34): (90, 38),
        ("24V", 88, 47): (85.8, 49.4),
    }
    for d in b.GetDrawings():
        if not isinstance(d, k.PCB_TEXT):
            continue
        if d.GetText() == "C45 POWER S2":
            d.SetText("C45B POWER S2")
        key = (d.GetText(), *k.ToMM(d.GetPosition()))
        if key in labels:
            d.SetPosition(pt(*labels.pop(key)))
    assert not labels
    for t in list(b.GetTracks()):
        a = k.ToMM(t.GetStart())
        if t.GetNetname() == "/LINE24":
            if a == (85, 46):
                t.SetEnd(pt(90, 46))
            else:
                assert a == (83.9625, 46)
        if t.GetNetname() == "/BOOST5":
            if a == (80, 18):
                t.SetEnd(pt(86.25, 18))
            elif a == (84, 18):
                b.Delete(t)
    b.BuildConnectivity()
    k.ZONE_FILLER(b).Fill(b.Zones())
    k.SaveBoard(str(target), b)


def inspect(out):
    import tempfile
    from collections import Counter

    from c11.inspect_pcb import audit
    from c22_inspect import routing_geometry, service

    path = BASE / "c46/power/power.kicad_pcb"
    with tempfile.TemporaryDirectory() as tmp:
        generated = Path(tmp) / "power.kicad_pcb"
        route(generated)
        assert generated.read_bytes() == path.read_bytes()
    power = k.LoadBoard(str(path))
    prev = k.LoadBoard(str(BASE / "c45/power/power.kicad_pcb"))

    def routes(board):
        return Counter((t.GetNetname(), routing_geometry(t)) for t in board.GetTracks())

    old, new = routes(prev), routes(power)
    assert new - old == Counter(
        [
            ("/LINE24", (k.F_Cu, (85, 46), (90, 46), 800000)),
            ("/BOOST5", (k.F_Cu, (80, 18), (86.25, 18), 760000)),
        ]
    )
    assert old - new == Counter(
        [
            ("/LINE24", (k.F_Cu, (85, 46), (89, 42), 800000)),
            ("/BOOST5", (k.F_Cu, (80, 18), (84, 18), 760000)),
            ("/BOOST5", (k.F_Cu, (84, 18), (85, 17), 760000)),
        ]
    )
    fp = {f.GetReference(): f for f in power.GetFootprints()}
    for ref, drill in [("C7", 0.8), ("C8", 1), ("J24", 0.75)]:
        for pad in fp[ref].Pads():
            assert k.ToMM(pad.GetDrillSize()) == (drill, drill)
    walls = [
        k.ToMM(a.GetStart())[0]
        for a in fp["J24"].GraphicalItems()
        if a.GetLayer() == k.F_Fab
        and hasattr(a, "GetStart")
        and a.GetStart().x == a.GetEnd().x
        and abs(a.GetStart().y - a.GetEnd().y) == 7900000
    ]
    assert sorted(walls) == [88.3, 92.8]
    report = audit(path.with_suffix(""), (0, 58), 2, out)
    report["service_placements"] = service(fp, out, False, BASE / "c45", 100)
    report["J24_fab_walls_x_mm"] = sorted(walls)
    report["C7_to_A1_VIN_length_mm"] = 6.25
    report["R7_to_J24_length_mm"] = 6.0375
    return report


if __name__ == "__main__":
    import json
    import sys

    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) == 1:
        route(BASE / "c46/power/power.kicad_pcb")
    else:
        print(json.dumps(inspect(Path(sys.argv[1]))))
