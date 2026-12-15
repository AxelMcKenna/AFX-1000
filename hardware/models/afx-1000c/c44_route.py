"""Reroute the fixed input on the C43 insert. KiCad 9."""

import json
import uuid
from pathlib import Path

import pcbnew as k

b = k.LoadBoard("c43/audio/insert.kicad_pcb")
dest = Path("c44/audio")
parts = {p["ref"]: p for p in json.loads((dest / "components.json").read_text())}


def identify(item, key):
    # Preserve plot ordering across builds without changing inherited item identifiers.
    item.m_Uuid.Clone(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, "afx-c44:" + key))))


def net(n):
    name = "/" + n if not n.startswith("unconnected-") else n
    if not b.FindNet(name):
        b.Add(k.NETINFO_ITEM(b, name))
    return b.FindNet(name)


def pt(xy):
    return k.VECTOR2I(*[round(x * 1e6) for x in xy])


for d in list(b.GetDrawings()):
    if isinstance(d, k.PCB_TEXT):
        d.SetText(d.GetText().replace("C43    DUAL", "C44    DUAL"))
for f in list(b.GetFootprints()):
    if f.GetReference() not in parts:
        b.Delete(f)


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
    t.SetWidth(600000)
    t.SetDrill(300000)
    identify(t, f"{n}:{x}:{y}")
    b.Add(t)


for t in list(b.GetTracks()):
    x, y = k.ToMM(t.GetStart())
    n = t.GetNetname()[1:]
    if (
        n.startswith(("HI_", "LO_", "ADC_", "NC_", "K2_RETURN"))
        or (n == "+5V" and x in (22.6, 22.8, 24.5) and 38 <= y < 54)
        or (n == "GND" and 19 <= x <= 45 and 8 <= y <= 22)
        or (
            n == "IN_L"
            and (x, y) in [(17, 35), (18, 34)]
            and not isinstance(t, k.PCB_VIA)
            and t.GetLayer() == k.F_Cu
        )
        or (n == "IN_R" and 19 <= x <= 38 and 39 <= y <= 44.7)
        or (n == "GAIN_LOW" and x == 45.4625)
    ):
        b.Delete(t)

link("IN_L", 0.2, (16.125, 35), (17, 35), (19.825, 35), (20.65, 35.825), (21, 35.825))
link("IN_R", 0.2, (17, 42), (19.4, 44.4), (32.1, 44.4), (32.1, 35.825))
# Keep the two signals separate over the ground fill. The through path
# touches all return pads in sequence before reaching the codec header.
for side, start, x, tap, sign in [("L", 600, 21, 26, -1), ("R", 610, 32.1, 31, 1)]:
    n = "ADC_" + side
    for i in range(5):
        y = round(35 - 3.6 * i, 3)
        resistor("R" + str(start + i), x, y, 90)
        if i:
            link(f"ATT{i}_{side}", 0.2, (x, round(y + 2.775, 3)), (x, round(y + 0.825, 3)))
        row = 18 - 2 * i
        resistor("R" + str(start + 5 + i), tap + sign * 0.825, row, 180 if sign == -1 else 0)
        via("GND", tap + sign * 2.75, row)
        link("GND", 0.25, (tap + sign * 1.65, row), (tap + sign * 2.75, row))
        if i:
            link(n, 0.25, (tap, row + 2), (tap, row))
link("ADC_L", 0.25, (21, 19.775), (21.4, 19.375), (24.625, 19.375), (26, 18))
link("ADC_R", 0.25, (32.1, 19.775), (32.1, 19.1), (31, 18))
link("ADC_L", 0.25, (26, 10), (29, 7), (37, 7))
link("ADC_R", 0.25, (31, 10), (31, 9.1), (31.6, 8.5), (34.8, 8.5), (35.84, 9.54), (37, 9.54))
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(dest / "insert.kicad_pcb"), b)
