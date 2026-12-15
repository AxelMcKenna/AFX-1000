"""Reroute the gain relays on the C38 insert. KiCad 9."""

import json
import uuid
from pathlib import Path

import pcbnew as k

b = k.LoadBoard("c38/audio/insert.kicad_pcb")
dest = Path("c39/audio")
parts = {p["ref"]: p for p in json.loads((dest / "components.json").read_text())}


def identify(item, key):
    # Preserve plot ordering across builds without changing C38 item identifiers.
    item.m_Uuid.Clone(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, "afx-c39:" + key))))


def net(n):
    name = "/" + n if not n.startswith("unconnected-") else n
    if not b.FindNet(name):
        b.Add(k.NETINFO_ITEM(b, name))
    return b.FindNet(name)


def pt(xy):
    return k.VECTOR2I(*[round(x * 1e6) for x in xy])


for d in list(b.GetDrawings()):
    if isinstance(d, k.PCB_TEXT):
        d.SetText(d.GetText().replace("C38    DUAL", "C39    DUAL"))
for ref in ("K2", "K3"):
    b.Delete(b.FindFootprintByReference(ref))
placements = [
    ("K2", 28, 42, 0),
    ("K3", 55, 42, 0),
    ("R540", 44, 37.3, 0),
    ("R541", 48.55, 45.1, 90),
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


def link(n, w, *xy, layer=k.F_Cu):
    for a, c in zip(xy, xy[1:]):
        t = k.PCB_TRACK(b)
        t.SetLayer(layer)
        t.SetNet(net(n))
        t.SetStart(pt(a))
        t.SetEnd(pt(c))
        t.SetWidth(round(w * 1e6))
        identify(t, f"{n}:{a}:{c}")
        b.Add(t)


# Preserve the entire clamp path. Split the driver branches at the series resistors.
for t in list(b.GetTracks()):
    p, q = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
    n = t.GetNetname()
    if n == "/A24" and p == (59.6, 40.2):
        b.Delete(t)
        continue
    if n == "/IN_R" and p in ((28.8, 44.4), (32.1, 44.4)) and p != q:
        b.Delete(t)
        continue
    if n == "/GAIN_LOW":
        if max(p[0], q[0]) <= 39.9:
            t.SetNet(net("K2_RETURN"))
        elif min(p[0], q[0]) >= 51.6 and min(p[1], q[1]) < 44.5:
            t.SetNet(net("K3_RETURN"))
        elif p[0] in (39.9, 45.2, 47.7, 51.6, 51.7, 52.5, 54.7):
            b.Delete(t)
            continue

    # Retain feed directions and space the inner toes and return vias.
    def shift(point):
        x, y = point
        if (n, x) in {("/PAD_L", 25.75), ("/OP_L", 52.75), ("/OP_R", 57.25)}:
            return ({25.75: 26.45, 52.75: 53.35, 57.25: 56.65}[x], y)
        return {
            (56.6, 37.2): (55.7, 37.25),
            (30.2, 44.4): (30.35, 44.7),
            (28.8, 44.4): (28.8, 44.7),
            (56.1, 42.2): (55.9, 42.4),
            (55.9, 42.2): (55.7, 42.4),
        }.get(point, point)

    if isinstance(t, k.PCB_VIA):
        t.SetPosition(pt(shift(p)))
    else:
        t.SetStart(pt(shift(p)))
        t.SetEnd(pt(shift(q)))
link("A24", 0.2, (59.6, 40.2), (56.65, 37.25), (55.7, 37.25), layer=k.B_Cu)
link("IN_R", 0.2, (19.4, 44.4), (28.5, 44.4), (28.8, 44.7))
link("IN_R", 0.2, (30.35, 44.7), (30.95, 44.7), (31.25, 44.4), (32.1, 44.4))
link("K2_RETURN", 0.25, (39.9, 35.3), (40.5375, 35.3), (42.5375, 37.3))
link("GAIN_LOW", 0.25, (45.4625, 37.3), (45.4625, 44.5625), (45.9, 45))
link("GAIN_LOW", 0.25, (45.9, 45), (47.1875, 45), (48.55, 43.6375))
link("K3_RETURN", 0.25, (48.55, 46.5625), (48.9875, 47), (53.2, 47), (54.7, 45.5), (54.7, 44.5))
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(dest / "insert.kicad_pcb"), b)
