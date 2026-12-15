"""Derive C51 from C50 using KiCad 9 pcbnew. Keep U1's isolated enable unchanged."""

import json
from copy import deepcopy
from pathlib import Path

import pcbnew as k
from c40_design import generate_board
from c46_power import pt

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "c50/power"


def contract():
    parts = json.loads((SOURCE / "components.json").read_text())
    refs = {p["ref"]: p for p in parts}
    for ref, donor, nets, note in [
        (
            "U14",
            "U7",
            "DEADLINE GND PROTECTED CT14 ON PROTECTED",
            "Fixed G18, 1.67 V. Sense ON upstream of R36. CT to VDD via R34.",
        ),
        ("R34", "R19", "PROTECTED CT14", "U14 delay selection. Fit 100k to VDD."),
        ("C34", "C10", "PROTECTED GND", "U14 local bypass."),
        ("R35", "R35", "PROTECTED DEADLINE", "U14 open drain pull-up. Verify 1.5% including drift."),
    ]:
        a = refs[ref]
        a.update({key: deepcopy(refs[donor][key]) for key in ["part", "footprint", "pins", "source"]})
        a["note"] = note
        for p, n in zip(a["pins"], nets.split(), strict=True):
            p["net"] = n
    refs["U14"]["part"] = "TPS3808G18DBVR"
    for ref in ("C2", "C4"):
        refs[ref]["part"] = "4.7u 35V X7R"
    refs["C9"]["part"] = refs["C10"]["part"]
    refs["C1"]["note"] = "Verify effective 0.80 to 1.20 uF over voltage, temperature and life."
    return parts


def build(dest):
    parts = contract()
    refs = {p["ref"]: p for p in parts}
    b = k.LoadBoard(str(SOURCE / "power.kicad_pcb"))
    fp = b.FindFootprintByReference
    k.KIID.SeedGenerator(51001)
    for ref in ("C2", "C4"):
        fp(ref).SetValue(refs[ref]["part"])
    for t in list(b.GetTracks()):
        xy = k.ToMM(t.GetStart())
        net = t.GetNetname()
        if net == "/DEADLINE" and xy == (21.35, 34.05):
            t.SetPosition(pt(21.35, 32.95))
            continue
        if net == "/DEADLINE" and k.ToMM(t.GetEnd()) == (21.35, 34.05):
            t.SetEnd(pt(21.35, 32.95))
            continue
        if (
            net == "/FILTERED_RUN"
            or (net == "/RUN" and xy[1] == 19.2)
            or (net == "/DEADLINE" and t.GetLayer() == 0 and xy[1] > 33 and not isinstance(t, k.PCB_VIA))
            or (net == "/GND" and xy in ((27, 34.1), (27, 35.3), (22.25, 36.1), (23.15, 37.15)))
        ):
            b.Delete(t)
            continue
        if (
            (
                net == "/STAR5"
                and xy in ((19.5, 32.5875), (27, 32.5875), (31, 32.5875), (28.55, 34.1375), (28.55, 35))
                and t.GetWidth() == 500000
            )
            or (
                net == "/BAD_N"
                and xy in ((17.1, 31.2), (26.8, 31.2))
                and not isinstance(t, k.PCB_VIA)
                and t.GetLayer() == 0
            )
            or (net == "/GND" and xy == (30.45, 36.4))
        ):
            b.Delete(t)
    b.Add(k.NETINFO_ITEM(b, "/CT14"))
    b.BuildListOfNets()
    b.Delete(fp("U14"))
    u = fp("U7").Duplicate()
    u.SetReference("U14")
    b.Add(u)
    for ref, x, y, angle in [
        ("R34", 24.65, 36.55, 0),
        ("R35", 21.77, 34.7, 90),
        ("C34", 27.85, 34.3, -90),
        ("U14", 24.65, 33.8, 0),
        ("C9", 30.8, 35.5, 0),
    ]:
        f = fp(ref)
        f.SetPosition(pt(x, y))
        f.SetOrientationDegrees(angle)
        f.SetValue(refs[ref]["part"])
        for pin in refs[ref]["pins"]:
            p = f.FindPadByNumber(pin["number"])
            p.SetNet(b.FindNet("/" + pin["net"]))
    for d in b.GetDrawings():
        if not isinstance(d, k.PCB_TEXT):
            continue
        if d.GetText() == "C45B POWER S2":
            d.SetText("C51 POWER S2")
        if d.GetText() == "U14":
            d.SetPosition(pt(24.65, 31.6))

    def line(net, *points, layer=0, w=0.24):
        for a, z in zip(points, points[1:]):
            t = k.PCB_TRACK(b)
            t.SetLayer(layer)
            t.SetNet(b.FindNet("/" + net))
            t.SetWidth(k.FromMM(w))
            t.SetStart(pt(*a))
            t.SetEnd(pt(*z))
            b.Add(t)

    def via(net, x, y):
        t = k.PCB_VIA(b)
        t.SetPosition(pt(x, y))
        t.SetWidth(k.F_Cu, k.FromMM(0.65))
        t.SetDrill(k.FromMM(0.3))
        t.SetNet(b.FindNet("/" + net))
        b.Add(t)

    line("BAD_N", (17.1, 31.2), (20.3, 31.2), (21, 30.5), (27.5, 30.5))
    line("STAR5", (19.5, 32.5875), (20.25, 32.5875), (21.3375, 31.5), (29.85, 31.5), (32.0875, 31.5), w=0.5)
    line("STAR5", (29.85, 31.5), (29.85, 35.5), (29.85, 35.815), (27.475, 38.19), w=0.5)
    via("GND", 31.75, 36.9)
    line("GND", (31.75, 35.5), (31.75, 36.9), w=0.32)
    line("DEADLINE", (21.35, 32.95), (21.45, 32.85), (21.77, 32.85), (23.5125, 32.85))
    line("DEADLINE", (21.77, 32.85), (21.77, 33.875))
    line("GND", (23.5125, 33.8), (24.175, 33.8), (24.65, 34.275))
    via("GND", 24.65, 34.275)
    line("GND", (27.85, 35.25), (27.85, 36), (27.4, 36.45))
    via("GND", 27.4, 36.45)
    line("CT14", (25.475, 36.55), (25.475, 35.0625), (25.7875, 34.75))
    line("ON", (25.7875, 33.8), (25.125, 33.8), (24.65, 33.325))
    via("ON", 24.65, 33.325)
    line("ON", (31.05, 28), (30.15, 27.1))
    via("ON", 30.15, 27.1)
    line("ON", (30.15, 27.1), (30.15, 27.825), (24.65, 33.325), layer=2)
    line("PROTECTED", (21.77, 35.525), (22.545, 34.75), (23.5125, 34.75), (23.5125, 36.2375), (23.825, 36.55))
    via("PROTECTED", 22.55, 36.55)
    line("PROTECTED", (22.55, 36.55), (23.825, 36.55))
    line("PROTECTED", (25.7875, 32.85), (27.85, 32.85))
    via("PROTECTED", 27.85, 32.3)
    line("PROTECTED", (27.85, 33.35), (27.85, 32.85), (27.85, 32.3))
    line("PROTECTED", (27.25, 25.1), (27.25, 26.75), (22.55, 31.45), (22.55, 36.55), layer=2)
    line("PROTECTED", (27.85, 32.3), (27.85, 33.95), (25.25, 36.55), (22.55, 36.55), layer=2)
    b.BuildConnectivity()
    k.ZONE_FILLER(b).Fill(b.Zones())
    dest.mkdir(exist_ok=True, parents=True)
    path = dest / "power.kicad_pcb"
    k.SaveBoard(str(path), b)
    generate_board(
        dest,
        "C51",
        "C49",
        path.read_text(),
        parts,
        "C49 INSERT / R38 100k / U14 G18 SENSE ON / R34 100k / C34 100n",
    )


if __name__ == "__main__":
    build(BASE / "c51/power")


def audit(root, *, build=build, contract=contract):
    """Read back board and bind schematic values, pad functions and actual CPL."""
    import tempfile

    from c11.inspect_pcb import audit as inspect

    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "power"
        build(dest)
        for file in dest.rglob("*"):
            if file.is_file() and file.suffix != ".kicad_prl":
                assert file.read_bytes() == (root / "power" / file.relative_to(dest)).read_bytes(), file.name
        meta = inspect(dest / "power", (0, 58), 2, Path(tmp))
        orient = (Path(tmp) / "power-orientation.csv").read_text()
        b = k.LoadBoard(str(dest / "power.kicad_pcb"))
        for part in contract():
            ref = part["ref"]
            fp = b.FindFootprintByReference(ref)
            assert fp.GetValue() == part["part"], ref
            for pin in part["pins"]:
                if pin["net"]:
                    assert fp.FindPadByNumber(pin["number"]).GetNetname() == "/" + pin["net"], (ref, pin)
        assert sum(p.IsOnLayer(k.F_Paste) for p in b.FindFootprintByReference("U14").Pads()) == 6
        pads = []
        for f in sorted(b.GetFootprints(), key=lambda x: x.GetReference()):
            for pad in f.Pads():
                box = pad.GetBoundingBox()
                pads.append(
                    (
                        f.GetReference(),
                        pad.GetNumber(),
                        *k.ToMM(pad.GetPosition()),
                        box.GetWidth() / 1e6,
                        box.GetHeight() / 1e6,
                        pad.GetNetname().lstrip("/"),
                    )
                )
        return dict(meta=meta, orient=orient, pads=pads)
