"""C48B panel. Keep C21 tracks, correct the key lands and add two C26 spurs."""

import sys
import uuid
from pathlib import Path

import pcbnew as k


def pt(x, y):
    return k.VECTOR2I(round(1e6 * x), round(1e6 * y))


def tag(item, key):
    item.m_Uuid.Clone(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, "afx-c48:" + key))))


b = k.LoadBoard("c21/controller/panel.kicad_pcb")
for item in b.GetDrawings():
    if isinstance(item, k.PCB_TEXT):
        item.SetText(item.GetText().replace("AFX-1000C    C21", "AFX-1000C    C48B"))
for i in range(1, 30):
    key = b.FindFootprintByReference(f"S{i}")
    assert key.GetValue() == "KH-6X6X5H-STM" and key.GetOrientationDegrees() == 0
    key.SetFPID(k.LIB_ID("RMX_C12", "KH_6x6_5_9mm"))
    for pad in key.Pads():
        dx, dy = k.ToMM(pad.GetPosition() - key.GetPosition())
        assert abs(dx) == 4 and abs(dy) == 2.25
        pad.SetPosition(key.GetPosition() + pt(4.5 if dx > 0 else -4.5, dy))
        pad.SetSize(pt(1, 1))
label = next(t for t in b.GetDrawings() if isinstance(t, k.PCB_TEXT) and t.GetText() == "4 DC").Duplicate()
label.SetText("C26  470u  16V")
label.SetPosition(pt(134, 41.5))
tag(label, "label")
b.Add(label)
name = "CP_Radial_D8.0mm_P3.50mm"
f = k.FootprintLoad("/usr/share/kicad/footprints/Capacitor_THT.pretty", name)
f.SetFPID(k.LIB_ID("Capacitor_THT", name))
b.Add(f)
f.SetReference("C26")
f.SetValue("16ZLH470MEFC8X11.5")
f.Reference().SetVisible(False)
f.Value().SetVisible(False)
f.SetPosition(pt(147.9, 39.4))
f.Flip(f.GetPosition(), k.FLIP_DIRECTION_LEFT_RIGHT)
f.SetOrientationDegrees(225)
tag(f, "C26")
for group, items in [("pad", f.Pads()), ("graphic", f.GraphicalItems()), ("field", f.GetFields())]:
    for i, item in enumerate(items):
        tag(item, group + str(i))
for index, net in enumerate(("/+5V", "/GND")):
    first = f.FindPadByNumber(str(index + 1))
    last = b.FindFootprintByReference("J4").FindPadByNumber(str(index + 3))
    assert last.GetNetname() == net
    first.SetNet(last.GetNet())
    assert k.ToMM(first.GetPosition()) == [(147.9, 39.4), (145.425126, 41.874874)][index]
    middle = [[pt(154.5, 39.4), pt(158.5, 43.4)], [pt(151.874874, 41.874874)]]
    pts = [first.GetPosition(), *middle[index], last.GetPosition()]
    for n, (a, z) in enumerate(zip(pts, pts[1:])):
        t = k.PCB_TRACK(b)
        t.SetNet(last.GetNet())
        t.SetLayer(k.F_Cu)
        t.SetStart(a)
        t.SetEnd(z)
        t.SetWidth(1200000)
        tag(t, net + str(n))
        b.Add(t)
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard(str(Path(sys.argv[1]) / "panel.kicad_pcb"), b)
