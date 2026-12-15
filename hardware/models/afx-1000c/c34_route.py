import json
from pathlib import Path

import pcbnew as k

b = k.LoadBoard("c32/audio/insert.kicad_pcb")
dest = Path("c34/audio")
parts = {p["ref"]: p for p in json.loads((dest / "components.json").read_text())}


def net(n):
    name = "/" + n if not n.startswith("unconnected-") else n
    if not b.FindNet(name):
        b.Add(k.NETINFO_ITEM(b, name))
    return b.FindNet(name)


def pt(xy):
    return k.VECTOR2I(*[round(x * 1e6) for x in xy])


for d in list(b.GetDrawings()):
    if isinstance(d, k.PCB_TEXT):
        d.SetText(d.GetText().replace("C32    DUAL", "C34    DUAL"))
placements = [
    ("U38", 71.3, 68.1, 0),
    ("C36", 71.95, 65.55, 180),
    ("R73", 74.875, 69.05, 0),
    ("R74", 84.925, 71.65, 0),
]
for ref, x, y, a in placements:
    p = parts[ref]
    lib, name = p["footprint"].split(":")
    f = k.FootprintLoad("/usr/share/kicad/footprints/" + lib + ".pretty", name)
    f.SetFPID(k.LIB_ID(lib, name))
    f.SetReference(ref)
    f.SetValue(p["part"])
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    b.Add(f)
    f.SetPosition(pt((x, y)))
    f.SetOrientationDegrees(a)
    for pin in p["pins"]:
        n = pin["net"] or ("unconnected-(" + ref + "-" + pin["name"] + "-Pad" + pin["number"] + ")")
        f.FindPadByNumber(pin["number"]).SetNet(net(n))
    print(
        ref, *[p.GetNetname()[1:] + "@" + ",".join(str(a) for a in k.ToMM(p.GetPosition())) for p in f.Pads()]
    )


def link(n, w, *xy, B=False):
    for a, c in zip(xy, xy[1:]):
        t = k.PCB_TRACK(b)
        t.SetLayer(2 if B else 0)
        t.SetNet(net(n))
        t.SetStart(pt(a))
        t.SetEnd(pt(c))
        t.SetWidth(round(w * 1e6))
        b.Add(t)


def via(n, *points):
    for p in points:
        t = k.PCB_VIA(b)
        t.SetPosition(pt(p))
        t.SetLayerPair(0, 2)
        t.SetWidth(0, 600000)
        t.SetDrill(300000)
        t.SetNet(net(n))
        b.Add(t)


def trace(n, *xy, B=False):
    link(n, 0.24, *xy, B=B)


b.FindFootprintByReference("J_BP2").FindPadByNumber("3").SetNet(net("D28"))
for t in list(b.GetTracks()):
    if t.GetNetname() != "/RELAY_PERMISSION":
        continue
    start, end = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
    if (start, end) in [((65.4, 69.9), (75.6, 69.9)), ((75.6, 69.9), (76.0, 70.3))]:
        b.Remove(t)
    elif min(start[0], end[0]) >= 75.6:
        t.SetNet(net("D28"))
trace("RELAY_PERMISSION", (65.4, 69.9), (67.4, 69.9), (69.2, 68.1), (70.1625, 68.1))
trace("D28_DRIVE", (72.4375, 69.05), (74.05, 69.05))
trace("D28", (75.7, 69.05), (75.7, 70), (76, 70.3))
link("+3V3", 0.32, (72.725, 65.55), (72.725, 66.8625), (72.4375, 67.15))
link("GND", 0.32, (71.175, 65.55), (70.15, 65.55))
link("GND", 0.32, (70.1625, 69.05), (70.7, 69.05), (71.3, 68.45))
via("GND", (70.15, 65.55), (71.3, 68.45))
link("+3V3", 0.32, (72.725, 65.55), (73.2, 65.55), (73.8, 66.15))
via("+3V3", (73.8, 66.15))
trace("D28", (83.5, 72.6), (83.5, 72.25), (84.1, 71.65))
link("GND", 0.32, (85.75, 71.65), (85.75, 71.20), (85.2, 70.65))
via("GND", (85.2, 70.65))
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(dest / "insert.kicad_pcb"), b)
