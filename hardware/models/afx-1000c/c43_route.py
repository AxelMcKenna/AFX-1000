"""Reroute the gain relays on the C42 insert. KiCad 9."""

import json
import uuid
from pathlib import Path

import pcbnew as k

b = k.LoadBoard("c42/audio/insert.kicad_pcb")
dest = Path("c43/audio")
parts = {p["ref"]: p for p in json.loads((dest / "components.json").read_text())}


def identify(item, key):
    # Preserve plot ordering across builds without changing C38 item identifiers.
    item.m_Uuid.Clone(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, "afx-c43:" + key))))


def net(n):
    name = "/" + n if not n.startswith("unconnected-") else n
    if not b.FindNet(name):
        b.Add(k.NETINFO_ITEM(b, name))
    return b.FindNet(name)


def pt(xy):
    return k.VECTOR2I(*[round(x * 1e6) for x in xy])


for d in list(b.GetDrawings()):
    if isinstance(d, k.PCB_TEXT):
        d.SetText(d.GetText().replace("C42    DUAL", "C43    DUAL"))
for f in list(b.GetFootprints()):
    if f.GetReference() not in parts:
        b.Delete(f)
for ref, x, y, a in [
    ("R410", 19, 34, 0),
    ("R411", 19, 31, 180),
    ("R412", 19, 28, 0),
    ("R419", 22, 28, 0),
    ("R430", 37, 40, 180),
    ("R431", 37, 32, 0),
    ("R432", 37, 29, 180),
    ("R439", 34, 29, 180),
    ("K2", 28, 42, 0),
]:
    p = parts[ref]
    f = b.FindFootprintByReference(ref)
    f.SetValue(p["part"])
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
    u, v = k.ToMM(t.GetEnd())
    name = t.GetNetname()[1:]
    if (
        (name, x, y) in [("+5V", 12.8, 22.2), ("+5V", 24, 37.7), ("VREF_2V5", 31, 51), ("GND", 20, 30.5)]
        or name.startswith(("INPUT_AC_", "PAD_", "BUF_", "ADC_AC_", "IP_", "ADC_"))
        or (name == "VREF_2V5" and min(y, v) < 40)
        or (name == "+5V" and (23.8 <= x <= 33 and 22 <= y < 36))
        or (name == "GND" and 24 <= x <= 39 and 22 <= y <= 35 and (x, y) != (38, 22))
    ):
        b.Delete(t)
via("IN_L", 17, 35)
# local routes
link("IN_L", 0.2, (17, 35), (18, 34), (18.175, 34))
link("IN_R", 0.2, (37.825, 40), (37.825, 42.725), (36.15, 44.4), (32.1, 44.4))
link("HI_L", 0.2, (19.825, 31), (19.825, 34), (19.825, 39.35), (21, 40.525), (21, 42.9))
via("HI_L", 21, 42.9)
link("HI_L", 0.2, (21, 42.9), (21, 45.05), layer=k.B_Cu)
via("HI_L", 21, 45.05)
link("HI_L", 0.2, (21, 45.05), (22.75, 45.05), (23.5, 45.8), (25, 45.8))
link("HI_R", 0.2, (36.175, 32), (36.175, 40), (36.175, 42.175), (34.75, 43.6))
via("HI_R", 34.75, 43.6)
link("HI_R", 0.2, (34.75, 43.6), (34.75, 45.75), (34.3, 46.2), (32.8, 46.2), layer=k.B_Cu)
via("HI_R", 32.8, 46.2)
link("HI_R", 0.2, (32.8, 46.2), (32.4, 45.8), (31, 45.8))
link(
    "LO_L",
    0.2,
    (18.175, 31),
    (18.175, 28),
    (18.175, 27.2),
    (18.65, 26.725),
    (20.7, 26.725),
    (21.175, 27.2),
    (21.175, 28),
)
link(
    "LO_R",
    0.2,
    (37.825, 32),
    (37.825, 29),
    (37.825, 28.2),
    (37.35, 27.725),
    (35.3, 27.725),
    (34.825, 28.2),
    (34.825, 29),
)
link("NC_L", 0.2, (22.825, 28), (22.825, 40.4), (23.825, 41.4), (25, 41.4))
link("NC_R", 0.2, (33.175, 29), (33.175, 32.5), (29.55, 36.125), (29.55, 40.95), (30, 41.4), (31, 41.4))
link(
    "ADC_L",
    0.2,
    (25, 43.6),
    (26.8, 43.6),
    (27, 43.4),
    (27, 36),
    (24.75, 33.75),
    (24.75, 16.425),
    (30.175, 11),
    (30.175, 8.75),
    (31.925, 7),
    (37, 7),
)
link(
    "ADC_R",
    0.2,
    (31, 43.6),
    (29.2, 43.6),
    (29, 43.4),
    (29, 33.5),
    (30.25, 32.25),
    (30.25, 19.75),
    (34, 16),
    (34, 11),
    (35.46, 9.54),
    (37, 9.54),
    (40.715, 9.54),
    (42.175, 11),
)
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(dest / "insert.kicad_pcb"), b)
