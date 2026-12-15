"""Route the protected reference on the C39 insert. KiCad 9."""

import json
import uuid
from pathlib import Path

import pcbnew as k

b = k.LoadBoard("c39/audio/insert.kicad_pcb")
dest = Path("c41/audio")
parts = {p["ref"]: p for p in json.loads((dest / "components.json").read_text())}


def identify(item, key):
    # Preserve plot ordering across builds without changing C39 item identifiers.
    item.m_Uuid.Clone(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, "afx-c41:" + key))))


def net(n):
    name = "/" + n if not n.startswith("unconnected-") else n
    if not b.FindNet(name):
        b.Add(k.NETINFO_ITEM(b, name))
    return b.FindNet(name)


def pt(xy):
    return k.VECTOR2I(*[round(x * 1e6) for x in xy])


for d in list(b.GetDrawings()):
    if isinstance(d, k.PCB_TEXT):
        d.SetText(d.GetText().replace("C39    DUAL", "C41    DUAL"))
placements = [("R542", 28.325, 33.10, 180)]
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


for i in ("3", "5"):
    b.FindFootprintByReference("U28").FindPadByNumber(i).SetNet(net("BIAS_IN"))
for t in list(b.GetTracks()):
    if t.GetNetname() != "/VREF_2V5":
        continue
    p, q = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
    if (p, q) == ((29.5, 31.875), (29.5, 30.875)):
        b.Delete(t)
    elif max(p[1], q[1]) < 31:
        t.SetNet(net("BIAS_IN"))

link("VREF_2V5", 0.2, (29.5, 31.875), (29.5, 32.75), (29.15, 33.1))
link("BIAS_IN", 0.2, (27.5, 33.1), (27.5, 30.875))
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(dest / "insert.kicad_pcb"), b)
