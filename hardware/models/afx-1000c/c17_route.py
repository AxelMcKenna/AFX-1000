"""Route the window comparator and independently monitored timer reservoir on the C16 insert."""

import uuid

import pcbnew as k
from c17_design import AUDIO, audio, prior

path = AUDIO / "insert.kicad_pcb"
board = k.LoadBoard(str(prior.AUDIO / "insert.kicad_pcb"))
for d in board.GetDrawings():
    if isinstance(d, k.PCB_TEXT):
        d.SetText(d.GetText().replace("AFX-1000C  /  C16", "AFX-1000C  /  C17"))
parts = {p["ref"]: p for p in audio()}
ids = {}


def point(pair):
    return k.VECTOR2I(*[round(n * 1e6) for n in pair])


def identify(item, name):
    ids[item.m_Uuid.AsString()] = str(uuid.uuid5(uuid.NAMESPACE_URL, "afx-c17/" + name))


nc = "unconnected-(U37-CT-Pad4)"


def net(n):
    return board.FindNet("/" + n if n else nc)


for n in ("OV_SENSE", "TIMER_VDD", "BIAS_FIRST", "BIAS_FILTERED", "LINE_BIAS", None):
    board.Add(k.NETINFO_ITEM(board, "/" + n if n else nc))
fps = {f.GetReference(): f for f in board.GetFootprints()}
board.Delete(fps.pop("U34"))
board.Remove(board.FindNet("unconnected-(U34-CT-Pad4)"))
for ref in ("R51", "R53", "R63"):
    fps[ref].SetValue(parts[ref]["part"])
fps["U33"].FindPadByNumber("6").SetNet(net("TIMER_VDD"))
for i in ("3", "5"):
    fps["U29"].FindPadByNumber(i).SetNet(net("LINE_BIAS"))
for ref, x, y, angle in [
    ("R72", 61.65, 41.25, -90),
    ("R71", 56.45, 77.5, 0),
    ("R68", 68.5, 51.25, 0),
    ("R69", 69.325, 53.5, -90),
    ("R70", 62, 34.75, 180),
    ("C59", 72.8, 50.75, 0),
    ("C60", 72.8, 54.5, 0),
    ("U34", 60, 83.5, 180),
    ("R65", 54.5, 81, 0),
    ("R66", 54.5, 83.5, 180),
    ("R67", 69, 81.5, 0),
    ("C57", 69, 77, 0),
    ("C58", 72.75, 82, 0),
    ("U37", 68, 85, 0),
]:
    p = parts[ref]
    lib, name = p["footprint"].split(":")
    f = k.FootprintLoad("/usr/share/kicad/footprints/" + lib + ".pretty", name)
    f.SetFPID(k.LIB_ID(lib, name))
    f.SetReference(ref)
    f.SetValue(p["part"])
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    board.Add(f)
    for j, item in enumerate([f, *f.GetFields(), *f.Pads(), *f.GraphicalItems()]):
        identify(item, ref + str(j))
    f.SetPosition(point((x, y)))
    f.SetOrientationDegrees(angle)
    for pin in p["pins"]:
        f.FindPadByNumber(pin["number"]).SetNet(net(pin["net"]))
for t in list(board.GetTracks()):
    x, y = k.ToMM(t.GetStart())
    n = t.GetNetname()
    front = t.GetLayer() == k.F_Cu and not isinstance(t, k.PCB_VIA)
    if n == "/VMID" and y <= 41:
        if y < 32:
            t.SetNet(net("LINE_BIAS"))
        elif x < 64.8:
            board.Delete(t)
        continue
    if (
        (
            n == "/+3V3"
            and front
            and (
                (x == 61.1375 and y == 82.55)
                or (58.8 < x < 59 and 84 < y < 86)
                or (66.1 < x < 66.2 and 77 <= y <= 77.1)
            )
        )
        or n == "/+3V3"
        and isinstance(t, k.PCB_VIA)
        and (x, y) in ((61.125, 81.4), (66.125, 76.125))
        or n == "/MID_SENSE"
        and y >= 80
    ):
        board.Delete(t)


def link(n, *coords, back=False, inner=False):
    for a, b in zip(coords, coords[1:]):
        t = k.PCB_TRACK(board)
        t.SetStart(point(a))
        t.SetEnd(point(b))
        t.SetLayer(k.In2_Cu if inner else k.B_Cu if back else k.F_Cu)
        t.SetWidth(200000)
        t.SetNet(net(n))
        identify(t, str((n, a, b, back)))
        board.Add(t)


def via(n, pos):
    v = k.PCB_VIA(board)
    v.SetPosition(point(pos))
    v.SetLayerPair(k.F_Cu, k.B_Cu)
    v.SetWidth(k.F_Cu, 600000)
    v.SetDrill(300000)
    v.SetNet(net(n))
    identify(v, str((n, pos)))
    board.Add(v)


link("A24", (60.375, 40.75), (61.325, 40.75), (61.65, 40.425))
link("SHUNT", (61.65, 42.075), (63.15, 42.075), (63.175, 42.05))
link("SHUNT", (55.625, 77.5), (55.625, 78.75))
link("MID_SENSE", (57.275, 77.5), (58.175, 78.4), (58.175, 78.55))
# SHUNT is low impedance in regulation. Sense it before the R52/C51 filter.
via("SHUNT", (63.175, 42.05))
link("SHUNT", (63.175, 42.05), (63.175, 65.25), (62.175, 66.25), back=True)
via("SHUNT", (62.175, 66.25))
link("SHUNT", (62.175, 66.25), (62.35, 66.425), (62.35, 72.4), inner=True)
via("SHUNT", (62.35, 72.4))
link("SHUNT", (62.35, 72.4), (61.625, 71.675), (60, 71.675), (60, 74.5), (60.675, 75.175), (60.675, 76.9))
via("SHUNT", (60.675, 76.9))
link("SHUNT", (60.675, 76.9), (57.975, 76.9), (56.125, 78.75), inner=True)
via("SHUNT", (56.125, 78.75))
link("SHUNT", (56.125, 78.75), (53.675, 78.75), (53.675, 81))
link("OV_SENSE", (55.325, 81), (55.325, 83.5))
link("OV_SENSE", (55.325, 81), (56.75, 81), (58.3, 82.55), (58.8625, 82.55))
link("GND", (53.675, 83.5), (52.5, 83.5))
via("GND", (52.5, 83.5))
link("MID_SENSE", (58.175, 80), (58.175, 80.125), (60.6, 82.55), (61.1375, 82.55))
link("MID_OK", (58.8625, 84.45), (61.1375, 84.45))
link("+3V3", (58.8625, 83.5), (57.25, 83.5), (57.25, 85.5), (58.25, 86.5), (58.9, 86.5))
# U37 monitors +3V3 upstream of the local hold supply.
link("MID_OK", (63.25, 84.45), (63.65, 84.05), (66.8625, 84.05))
link("GND", (66.8625, 85), (65.625, 85))
via("GND", (65.625, 85))
link("+3V3", (66.8625, 85.95), (67.825, 85.95), (67.825, 85.4), (68.225, 85), (69.1375, 85))
link("+3V3", (66.8625, 85.95), (66.8625, 87.125), (66.875, 87.125))
via("+3V3", (66.875, 87.125))
link("+3V3", (66.875, 87.125), (66.875, 81.95), (65.825, 80.9), back=True)
link("+3V3", (65.825, 82), (67.675, 82), (68.175, 81.5))
link("TIMER_VDD", (66.1375, 77.05), (68.05, 77))
via("TIMER_VDD", (67.125, 77.025))
link("TIMER_VDD", (67.125, 77.025), (69.825, 79.725), (69.825, 80.5), back=True)
via("TIMER_VDD", (69.825, 80.5))
link("TIMER_VDD", (69.825, 80.5), (69.825, 81.5), (70.55, 81.5), (71.8, 82))
link("TIMER_VDD", (69.825, 81.5), (69.825, 83.3625), (69.1375, 84.05))
link("GND", (69.95, 77), (71.25, 77))
via("GND", (71.25, 77))
link("GND", (73.7, 82), (75, 82))
via("GND", (75, 82))
link("VMID", (64.875, 52.35), (66.575, 52.35), (67.675, 51.25))
link("BIAS_FIRST", (69.325, 52.675), (69.325, 51.25), (70.825, 51.25), (71.325, 50.75))
link("BIAS_FILTERED", (69.325, 54.325), (71.15, 54.325), (71.325, 54.5))
link("BIAS_FILTERED", (69.325, 54.325), (62.2, 54.325))
via("BIAS_FILTERED", (62.2, 54.325))
link("BIAS_FILTERED", (62.2, 54.325), (62.2, 36.375), (62.825, 35.75), back=True)
via("BIAS_FILTERED", (62.825, 35.75))
link("BIAS_FILTERED", (62.825, 35.75), (62.825, 34.75))
link("LINE_BIAS", (61.175, 34.75), (60.125, 34.75), (60.125, 33.75), (59.5, 33.125), (59.5, 31.875))
for y in (50.75, 54.5):
    link("GND", (74.275, y), (75.5, y))
    via("GND", (75.5, y))
k.ZONE_FILLER(board).Fill(board.Zones())
k.SaveBoard(str(path), board)
s = path.read_text()
for before, after in ids.items():
    s = s.replace(before, after)
path.write_text(s)
# KiCad sorts by UUID on save. Re-serialize after substituting stable IDs.
k.SaveBoard(str(path), k.LoadBoard(str(path)))
