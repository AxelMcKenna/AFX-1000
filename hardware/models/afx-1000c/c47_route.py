"""C47B layout from C46-M1. No via changes. One common feed, two independent midpoints."""

import json
import uuid
from pathlib import Path

import pcbnew as k

dest = Path("c47/audio")
parts = {p["ref"]: p for p in json.loads((dest / "components.json").read_text())}
b = k.LoadBoard("c46/audio/insert.kicad_pcb")


def identify(item, key):
    item.m_Uuid.Clone(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, "afx-c47:" + key))))


def net(n):
    if not b.FindNet("/" + n):
        b.Add(k.NETINFO_ITEM(b, "/" + n))
    return b.FindNet("/" + n)


def pt(pair):
    return k.VECTOR2I(*[round(v * 1e6) for v in pair])


def link(n, *points, w=0.4):
    for a, c in zip(points, points[1:]):
        t = k.PCB_TRACK(b)
        t.SetLayer(k.F_Cu)
        t.SetNet(net(n))
        t.SetWidth(round(w * 1e6))
        t.SetStart(pt(a))
        t.SetEnd(pt(c))
        identify(t, f"{n}:{a}:{c}")
        b.Add(t)


for d in b.GetDrawings():
    if isinstance(d, k.PCB_TEXT):
        d.SetText(d.GetText().replace("C46-M1    DUAL", "C47B    DUAL"))
removed = []
for t in list(b.GetTracks()):
    if isinstance(t, k.PCB_VIA):
        continue
    a, c = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
    if (t.GetNetname() == "/GAIN_LOW" and max(a[0], c[0]) > 47) or (
        t.GetNetname() == "/K3_RETURN" and min(a[0], c[0]) < 49
    ):
        removed.append(t.GetNetname())
        b.Delete(t)
assert sorted(removed) == ["/GAIN_LOW"] * 2 + ["/K3_RETURN"] * 2
b.Delete(b.FindFootprintByReference("R541"))
for ref, x, y, angle in [
    ("R541", 47.7, 40.85, 90),
    ("R543", 47.7, 36.05, 90),
    ("R544", 45.0, 40.85, 90),
    ("R545", 45.0, 36.05, 90),
]:
    spec = parts[ref]
    lib, name = spec["footprint"].split(":")
    f = k.FootprintLoad("/usr/share/kicad/footprints/" + lib + ".pretty", name)
    f.SetFPID(k.LIB_ID(lib, name))
    f.SetReference(ref)
    f.SetValue(spec["part"])
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    identify(f, ref)
    for group, items in [("pads", f.Pads()), ("graphic", f.GraphicalItems()), ("field", f.GetFields())]:
        for i, item in enumerate(items):
            identify(item, f"{ref}.{group}.{i}")
    b.Add(f)
    f.SetPosition(pt((x, y)))
    f.SetOrientationDegrees(angle)
    for pin in spec["pins"]:
        f.FindPadByNumber(pin["number"]).SetNet(net(pin["net"]))


link(
    "K3_RETURN",
    (45.0, 42.3125),
    (47.7, 42.3125),
    (48.1, 42.3125),
    (48.9, 43.1125),
    (48.9, 46.2),
    (49.7, 47),
    (53.2, 47),
    w=0.35,
)
link("BALLAST_A", (47.7, 37.5125), (47.7, 39.3875))
link("BALLAST_B", (45.0, 37.5125), (45.0, 39.3875))
link(
    "GAIN_LOW",
    (47.7, 34.5875),
    (45.0, 34.5875),
    (44.05, 34.5875),
    (43.5, 35.1375),
    (43.5, 42.85),
    (43.95, 43.3),
    (45.5, 43.3),
    (45.9, 43.7),
    (45.9, 45),
    w=0.30,
)
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(dest / "insert.kicad_pcb"), b)
