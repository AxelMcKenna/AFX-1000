"""Split the reference divider. Use the existing sense pair of vias and back trace."""

import re
import uuid

import pcbnew as k
from c16_design import AUDIO, MONITORS, R_VALUES, audio, prior


def uid(tag):
    return uuid.uuid5(uuid.NAMESPACE_URL, "afx-c16/" + tag)


s = (prior.AUDIO / "insert.kicad_pcb").read_text().replace("AFX-1000C  /  C15", "AFX-1000C  /  C16")
i = s.index("\n\t(footprint ")
s = s[:i] + '\n\t(net 76 "/REF_SENSE")' + s[i:]
parts = {p["ref"]: p for p in audio()}


def bounds(ref):
    i = s.rindex("\n\t(footprint ", 0, s.index(f'(property "Reference" "{ref}"'))
    return i, s.index("\n\t)\n", i) + 3


i, j = bounds("R501")
tap = (
    s[i:j]
    .replace("(at 17 52)", "(at 13 52)")
    .replace('"R501"', '"R60"')
    .replace('"10k 0.1%"', '"2.67k 0.1%"')
    .replace('(net 29 "/GND")', '(net 76 "/REF_SENSE")')
)
tap = re.sub(r'\(uuid "([^"]+)"\)', lambda m: f'(uuid "{uid(m[1])}")', tap)
s = s[:j] + tap + s[j:]
for ref in (*MONITORS, *R_VALUES):
    if ref in ("R61", "R62", "R63", "R64"):
        continue
    i, j = bounds(ref)
    fp = re.sub(r'\(property "Value" "[^"]+"', f'(property "Value" "{parts[ref]["part"]}"', s[i:j])
    if ref in ("R501", "U32"):
        assert fp.count('(net 60 "/VREF_2V5")') == 1
        fp = fp.replace('(net 60 "/VREF_2V5")', '(net 76 "/REF_SENSE")')
    s = s[:i] + fp + s[j:]

extra = ""
for start, end, net in [
    ("13.825 52", "16.175 52", 76),
    ("12.175 52", "12.175 51.5", 60),
    ("12.175 51.5", "13.175 50.5", 60),
    ("13.175 50.5", "17.875 50.5", 60),
]:
    extra += f'\n\t(segment (start {start}) (end {end}) (width 0.2) (layer "F.Cu") (net {net}) (uuid "{uid(start)}"))'
i = s.index("\n\t(zone\n")
path = AUDIO / "insert.kicad_pcb"
path.write_text(s[:i] + extra + s[i:])
board = k.LoadBoard(str(path))
sense = board.FindNet("/REF_SENSE")
for t in list(board.GetTracks()):
    if t.GetNetname() != "/VREF_2V5":
        continue
    a, b = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
    if a == (16.125, 52) and b == (17, 52):
        board.Delete(t)
    elif max(a[0], b[0]) < 17.5 and min(a[1], b[1]) >= 52:
        t.SetNet(sense)


def point(pair):
    return k.VECTOR2I(*[round(n * 1e6) for n in pair])


ids = {}


def identify(item, name):
    ids[item.m_Uuid.AsString()] = str(uid(name))


nc = "unconnected-(U34-CT-Pad4)"


def net(n):
    return board.FindNet("/" + n if n else nc)


for n in ("MID_OK", "MID_SENSE", "SHUNT", "SHUNT_FB", None):
    board.Add(k.NETINFO_ITEM(board, "/" + n if n else nc))
fps = {f.GetReference(): f for f in board.GetFootprints()}
for ref, x, y, angle in [
    ("R51", 62.35, 43.5, 0),
    ("R52", 64, 41, 0),
    ("R54", 61.55, 76.95, -90),
    ("U36", 63.5, 46.5, 0),
    ("R61", 60.6, 46.5, -90),
    ("R62", 62, 50.25, 0),
    ("U34", 60, 83.5, 180),
    ("R63", 59, 79, 0),
    ("C56", 59.85, 86.5, 0),
    ("R64", 65, 82, 0),
    ("R53", 59, 76, 0),
    ("U33", 65, 78, 0),
]:
    p = parts[ref]
    if ref not in fps:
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
    else:
        f = fps[ref]
    f.SetPosition(point((x, y)))
    f.SetOrientationDegrees(angle)
    for pin in p["pins"]:
        f.FindPadByNumber(pin["number"]).SetNet(net(pin["net"]))

for t in list(board.GetTracks()):
    a, b = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
    x, y = a
    n = t.GetNetname()
    if (
        n == "/SEND"
        and a == (43.625, 47.5)
        or n == "/VMID"
        and (a == (63.175, 53) or a == (64.875, 48.125) or b == (64.875, 48.125))
        or n == "/+3V3"
        and isinstance(t, k.PCB_VIA)
        and a == (63.875, 79.875)
        or n == "/V24_SENSE"
        and b == (59.875, 75.5)
        or n == "/GND"
        and y == 53
        and 64 < x < 66
        or n == "/VMID"
        and y == 41
        and min(x, b[0]) == 64
        or n == "/VMID"
        and x == 64
        and b[0] == 64
        and y == 41
        or n == "/A24"
        and y == 41
        and x >= 60.375
        or n == "/+3V3"
        and t.GetLayer() == k.F_Cu
        and not isinstance(t, k.PCB_VIA)
        and 63.8 < x < 64
        and 78.9 < y < 80
        or n == "/V24_SENSE"
        and max(x, b[0]) < 60
    ):
        board.Delete(t)


def link(n, *coords, back=False):
    for a, b in zip(coords, coords[1:]):
        t = k.PCB_TRACK(board)
        t.SetStart(point(a))
        t.SetEnd(point(b))
        t.SetLayer(k.B_Cu if back else k.F_Cu)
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


link("A24", (60.375, 40.75), (60.375, 42.35), (61.525, 43.5))
link("VMID", (64, 40.125), (64, 40.3), (64.7, 41), (64.825, 41))
link("SEND", (43.625, 47.5), (56.75, 47.5), (60.75, 51.5), (65.5, 51.5), (69.5, 47.5), (74.375, 47.5))
link("VMID", (64.875, 42.125), (64.875, 52.35), back=True)
via("VMID", (64.875, 52.35))
link("VMID", (64.875, 52.35), (64.875, 52.125))
link(
    "SHUNT", (63.175, 41), (63.175, 43.5), (63.175, 44.9375), (62.5625, 45.55), (60.6, 45.55), (60.6, 45.675)
)
link("SHUNT_FB", (60.6, 47.325), (60.725, 47.45), (62.5625, 47.45), (62.5625, 48.8625), (61.175, 50.25))
link("GND", (64.4375, 46.5), (65.75, 46.5))
via("GND", (65.75, 46.5))
link("GND", (62.825, 50.25), (63.875, 50.25))
via("GND", (63.875, 50.25))
link("V24_SENSE", (64.25, 75.5), (61.55, 75.5), (61.55, 76.125))
link("GND", (61.55, 77.775), (61.775, 78), (62.625, 78))
link(
    "MID_SENSE",
    (59.825, 76),
    (59.825, 76.9),
    (58.175, 78.55),
    (58.175, 79),
    (58.175, 80),
    (57.55, 80.625),
    (57.55, 83.15),
    (57.9, 83.5),
    (58.8625, 83.5),
)
link("MID_OK", (61.1375, 84.45), (63.25, 84.45), (63.25, 79.5625), (63.8625, 78.95))
link("GND", (61.1375, 83.5), (62.25, 83.5))
via("GND", (62.25, 83.5))
link("GND", (60.8, 86.5), (62, 86.5))
via("GND", (62, 86.5))
link("+3V3", (61.1375, 82.55), (61.125, 81.4))
via("+3V3", (61.125, 81.4))
link("+3V3", (61.125, 81.4), (62.35, 81.4), (63.875, 79.875), back=True)
link("+3V3", (58.8625, 84.45), (58.9, 84.4875), (58.9, 86.5), (57.625, 86.5))
via("+3V3", (57.625, 86.5))
link("+3V3", (57.625, 86.5), (57.625, 81.4), (61.125, 81.4), back=True)

link("MID_OK", (63.25, 82), (64.175, 82))
link("+3V3", (65.825, 82), (65.825, 80.9))
via("+3V3", (65.825, 80.9))
link("+3V3", (65.825, 80.9), (65.825, 79.875), back=True)
k.ZONE_FILLER(board).Fill(board.Zones())
k.SaveBoard(str(path), board)
s = path.read_text()
for before, after in ids.items():
    s = s.replace(before, after)
path.write_text(s)
# KiCad sorts by UUID on save. Re-serialize after substituting stable IDs.
k.SaveBoard(str(path), k.LoadBoard(str(path)))
