import json
from pathlib import Path

import pcbnew as k

b = k.LoadBoard("c33/power/power.kicad_pcb")
dest = Path("c35/power")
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
        d.SetText(d.GetText().replace("C33 POWER", "C35 POWER"))
        label = d.GetText()
        if label in ("1+", "2-", "3+", "4-"):
            d.SetPosition(pt((k.ToMM(d.GetPosition())[0], 37.9)))
        elif label in ("J3 +", "J4 WIRES", "U3  LATCH"):
            d.SetPosition(
                pt({"J3 +": (54.8, 43.85), "J4 WIRES": (40.75, 32.9), "U3  LATCH": (23, 51.3)}[label])
            )
placements = [
    ("R39", 46, 41.2, 0),
    ("U16", 42.05, 41.35, 0),
    ("C36", 39.35, 41.4, 90),
    ("U17", 30.95, 53.45, 180),
    ("C37", 30, 56.10, 0),
    ("R40", 28, 51.8, -90),
    ("C38", 25.35, 54, 180),
    ("R41", 34.5, 52.95, 180),
    ("R42", 34.5, 54.6, 0),
]
for ref, x, y, a in placements:
    p = parts[ref]
    lib, name = p["footprint"].split(":")
    f = k.FootprintLoad(
        str(dest / "RMX_C12.pretty")
        if lib == "RMX_C12"
        else "/usr/share/kicad/footprints/" + lib + ".pretty",
        name,
    )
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


for ref, pin in [("C35", "1"), ("U15", "6")]:
    b.FindFootprintByReference(ref).FindPadByNumber(pin).SetNet(net("LIMITED5"))
for t in list(b.GetTracks()):
    if t.GetNetname() != "/INSERT5":
        continue
    x, y = k.ToMM(t.GetStart())
    if x >= 52.35 and y == 36.1375 or x == 54.4125:
        t.SetNet(net("LIMITED5"))
    elif y < 49.65:
        b.Delete(t)
link("LIMITED5", 0.75, (52.35, 38), (51.95, 38.4), (45.5, 38.4), (44.7, 39.2), (44.7, 41.2))
link("INSERT5", 0.75, (47.015, 41.2), (49.8, 41.2), (50.7, 40.3), (51, 40.3))
trace("LIMITED5", (43, 42), (43.5, 42), (44.02, 42.52), (45.2, 42.52), (45.45, 42.27), (45.45, 41.2))
trace("INSERT5", (43, 41.35), (43.35, 41.35), (43.7, 41), (43.7, 39.8))
via("INSERT5", (43.7, 39.8), (46.45, 39.55))
trace("INSERT5", (43.7, 39.8), (46.2, 39.8), (46.45, 39.55), B=True)
trace("INSERT5", (46.45, 39.55), (46.55, 39.65), (46.55, 41.2))
via("INSERT5", (47.5, 39.55))
trace("INSERT5", (47.5, 39.55), (47.5, 41.2))
trace(
    "INSERT5",
    (47.5, 39.55),
    (47.5, 41.45),
    (46.35, 42.6),
    (46.65, 42.9),
    (46.65, 48.3),
    (46.2, 48.75),
    (46.2, 49.65),
    B=True,
)
trace("GND", (41.1, 40.7), (41.1, 41.35), (40.15, 41.35), (39.425, 40.625), (39.35, 40.625))
via("GND", (40.15, 40.4))
trace("GND", (40.15, 40.4), (40.15, 41.35))
trace("PROTECTED", (41.1, 42), (39.35, 42), (38.35, 42))
via("PROTECTED", (38.35, 42))
trace("PROTECTED", (38.35, 42), (37.6, 42), B=True)

trace("I_MON", (43, 40.7), (43, 39.5), (42.55, 39.05))
via("I_MON", (42.55, 39.05), (28, 49.75))
trace(
    "I_MON",
    (42.55, 39.05),
    (40.45, 39.05),
    (39.15, 40.35),
    (39.15, 44.25),
    (36.65, 46.75),
    (34.5, 46.75),
    (32, 49.25),
    (28.5, 49.25),
    (28, 49.75),
    B=True,
)
trace("I_MON", (28, 49.75), (28, 50.975))
trace("I_AVG", (30, 52.8), (28, 52.8), (26.8, 54), (26.3, 54))
trace("GND", (24.4, 54), (23.2, 54))
via("GND", (23.2, 54))
trace("GND", (31.9, 53.45), (32.7, 53.45))
via("GND", (32.7, 53.45))
trace("GND", (30.95, 56.1), (32, 56.1), (32.25, 56.35))
via("GND", (32.25, 56.35))
trace("I_TRIP", (31.9, 52.8), (33.525, 52.8), (33.675, 52.95), (33.675, 54.6))
trace("GND", (35.325, 54.6), (36.4, 54.6))
via("GND", (36.4, 54.6))
trace("BAD_N", (31.9, 54.1), (31.9, 55), (32.5, 55.6), (34, 55.6))
via("BAD_N", (34, 55.6))
trace("BAD_N", (34, 55.6), (34, 51.35), B=True)
trace("PROTECTED", (30, 54.1), (30, 55.1), (29, 56.1), (28, 56.1))
via("PROTECTED", (28, 56.1), (40, 53))
trace("PROTECTED", (40, 53), (41.4, 53))
trace("PROTECTED", (28, 56.1), (28.95, 57.05), (35, 57.05), (39.05, 53), (40, 53), B=True)
trace("REF25", (42.5375, 47.6), (43.7, 47.6))
via("REF25", (43.7, 47.6), (32, 50.6))
trace("REF25", (43.7, 47.6), (42, 49.3), (33.3, 49.3), (32, 50.6), B=True)
trace("REF25", (32, 50.6), (32, 51), (33.1, 52.1), (34.95, 52.1), (35.325, 52.475), (35.325, 52.95))
k.SaveBoard(str(dest / "power.kicad_pcb"), b)
b = k.LoadBoard(str(dest / "power.kicad_pcb"))
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(dest / "power.kicad_pcb"), b)
