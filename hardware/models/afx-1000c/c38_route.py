"""Reroute only the fused 5 V entry on the C37 insert. KiCad 9."""

import json
import uuid
from pathlib import Path

import pcbnew as k

b = k.LoadBoard("c37/audio/insert.kicad_pcb")
dest = Path("c38/audio")
parts = {p["ref"]: p for p in json.loads((dest / "components.json").read_text())}


def identify(item, key):
    # Preserve plot ordering across builds without changing C37 item identifiers.
    item.m_Uuid.Clone(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, "afx-c38:" + key))))


def net(n):
    name = "/" + n if not n.startswith("unconnected-") else n
    if not b.FindNet(name):
        b.Add(k.NETINFO_ITEM(b, name))
    return b.FindNet(name)


def pt(xy):
    return k.VECTOR2I(*[round(x * 1e6) for x in xy])


for d in list(b.GetDrawings()):
    if isinstance(d, k.PCB_TEXT):
        d.SetText(d.GetText().replace("C37    DUAL", "C38    DUAL"))
placements = [
    ("U39", 14, 14.9, -90),
    ("C504", 14, 11.4, 180),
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
    identify(f, ref)
    for group, items in [("pad", f.Pads()), ("graphic", f.GraphicalItems()), ("field", f.GetFields())]:
        for i, item in enumerate(items):
            identify(item, f"{ref}.{group}.{i}")
    b.Add(f)
    f.SetPosition(pt((x, y)))
    f.SetOrientationDegrees(a)
    for pin in p["pins"]:
        n = pin["net"] or ("unconnected-(" + ref + "-" + pin["name"] + "-Pad" + pin["number"] + ")")
        f.FindPadByNumber(pin["number"]).SetNet(net(n))


def link(n, w, *xy):
    for a, c in zip(xy, xy[1:]):
        t = k.PCB_TRACK(b)
        t.SetLayer(k.F_Cu)
        t.SetNet(net(n))
        t.SetStart(pt(a))
        t.SetEnd(pt(c))
        t.SetWidth(round(w * 1e6))
        identify(t, f"{n}:{a}:{c}")
        b.Add(t)


# Preserve all load endpoints. Rejoin the two perimeter feeders after U39.
b.FindFootprintByReference("F1").FindPadByNumber("2").SetNet(net("FUSED5"))
remove = {
    ((11.4, 8), (9.65, 6.25)),
    ((9.65, 6.25), (7, 6.25)),
    ((11.4, 8), (16.4, 3)),
    ((16.4, 3), (71, 3)),
    ((11.4, 8), (11.4, 17.65)),
    ((11.4, 17.65), (10.05, 19)),
    ((10.05, 19), (10.05, 24.95)),
    ((10.05, 24.95), (10, 25)),
}
for t in list(b.GetTracks()):
    ends = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
    if t.GetNetname() == "/+5V" and ends in remove:
        b.Delete(t)
        remove.remove(ends)
    elif isinstance(t, k.PCB_VIA) and t.GetNetname() == "/GND" and ends[0] == (14, 14):
        t.SetPosition(pt((11.95, 12.5)))
assert not remove
link("FUSED5", 0.90, (11.4, 8), (12.45, 8), (14.95, 10.50), (14.95, 11.4))
link("FUSED5", 0.48, (14.95, 11.4), (14.95, 13.7625))
link("GND", 0.45, (14, 13.7625), (13.05, 13.7625), (13.05, 11.4))
link("GND", 0.48, (13.05, 11.4), (11.95, 12.5))
link("+5V", 0.48, (14.95, 16.0375), (14.95, 17.5))
link("+5V", 0.7, (14.95, 17.5), (11.55, 17.5), (10.05, 19), (10.05, 24.95), (10, 25))
link("+5V", 1.2, (14.95, 17.5), (16.4, 17.5), (17.6, 16.3), (17.6, 5.75), (20.35, 3), (71, 3))
link("+5V", 0.9, (17.6, 5.75), (7.5, 5.75), (7, 6.25))
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(dest / "insert.kicad_pcb"), b)
