"""Route the incoming supply monitor on the C44 insert. KiCad 9."""

import json
import uuid
from pathlib import Path

import pcbnew as k

dest = Path("c46/audio")
path = dest / "insert.kicad_pcb"
path.write_text(Path("c44/audio/insert.kicad_pcb").read_text().replace("/REF_SENSE", "/ENTRY_SENSE"))
b = k.LoadBoard(str(path))
parts = {p["ref"]: p for p in json.loads((dest / "components.json").read_text())}


def identify(item, key):
    # Preserve plot ordering across builds without changing inherited item identifiers.
    item.m_Uuid.Clone(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, "afx-c46:" + key))))


def net(n):
    name = "/" + n if not n.startswith("unconnected-") else n
    if not b.FindNet(name):
        b.Add(k.NETINFO_ITEM(b, name))
    return b.FindNet(name)


def pt(xy):
    return k.VECTOR2I(*[round(x * 1e6) for x in xy])


for d in list(b.GetDrawings()):
    if isinstance(d, k.PCB_TEXT):
        d.SetText(d.GetText().replace("C44    DUAL", "C46-M1    DUAL"))
for f in list(b.GetFootprints()):
    if f.GetReference() not in parts or f.GetReference() == "R60":
        b.Delete(f)


# Restore the four board-only mounts, which are absent from the electrical BOM.
mechanical = k.LoadBoard("c42/audio/insert.kicad_pcb")
mounts = [fp for fp in mechanical.GetFootprints() if fp.GetReference().startswith("H")]
assert sorted(fp.GetReference() for fp in mounts) == ["H1", "H2", "H3", "H4"]
for fp in mounts:
    b.Add(k.FOOTPRINT(fp))


def resistor(ref, x, y, a):
    spec = parts[ref]
    lib, name = spec["footprint"].split(":")
    f = k.FootprintLoad("/usr/share/kicad/footprints/" + lib + ".pretty", name)
    f.SetFPID(k.LIB_ID(lib, name))
    f.SetReference(ref)
    f.SetValue(spec["part"])
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    identify(f, ref)
    for group, items in [("pad", f.Pads()), ("graphic", f.GraphicalItems()), ("field", f.GetFields())]:
        for i, item in enumerate(items):
            identify(item, f"{ref}.{group}.{i}")
    b.Add(f)
    f.SetPosition(pt((x, y)))
    f.SetOrientationDegrees(a)
    for pin in spec["pins"]:
        f.FindPadByNumber(pin["number"]).SetNet(net(pin["net"]))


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


def via(n, x, y):
    t = k.PCB_VIA(b)
    t.SetPosition(pt((x, y)))
    t.SetNet(net(n))
    t.SetWidth(k.F_Cu, 600000)
    t.SetDrill(300000)
    identify(t, f"{n}:{x}:{y}")
    b.Add(t)


for t in list(b.GetTracks()):
    n = t.GetNetname()
    a, c = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
    if n == "/VREF_2V5" or (n == "/ENTRY_SENSE" and a[1] == c[1] == 52):
        b.Delete(t)
for ref in ["R500", "R501"]:
    fp = b.FindFootprintByReference(ref)
    fp.SetValue(parts[ref]["part"])
    fp.FindPadByNumber("2").SetNet(net("GND"))
resistor("R542", 10.825, 11.575, -90)
resistor("R60", 15.3, 8.65, 0)
link("FUSED5", 0.25, (11.4, 8), (11.4, 10.175), (10.825, 10.75))
link("GND", 0.25, (10.825, 12.4), (11.85, 12.4), (11.95, 12.5))
link("GND", 0.25, (17.825, 49), (18.875, 49))
via("GND", 18.875, 49)
link("FUSED5", 0.2, (12.45, 8), (13.1, 8.65), (14.475, 8.65))
n = "ENTRY_SENSE"
link(n, 0.2, (16.125, 8.65), (16.125, 9.7))
via(n, 16.125, 9.7)
link(n, 0.2, (16.125, 9.7), (16.125, 19.525), (15.5, 20.15), layer=k.B_Cu)
via(n, 15.5, 20.15)
link(n, 0.2, (15.5, 20.15), (15.5, 32))
via(n, 15.5, 32)
link(n, 0.2, (15.5, 32), (15.5, 45.5), (14.5, 46.5), (14.5, 48.5), layer=k.B_Cu)
via(n, 14.5, 48.5)
link(n, 0.2, (14.5, 48.5), (14.5, 50.325), (16.175, 52), (16.125, 52))
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(path), b)
