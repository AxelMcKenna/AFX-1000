"""KiCad assembly and placement checks for both C37 boards."""

import json
import sys
import tempfile
from pathlib import Path

import c37_design as design
import pcbnew as k
from c36_inspect import run


def relay_lands():
    """K046-E1 bottom view converted to the C37 component view."""
    pcb = k.LoadBoard(str(design.AUDIO / "insert.kicad_pcb"))
    relay = pcb.FindFootprintByReference("K1")
    assert relay.GetLayerName() == "F.Cu" and relay.GetValue() == "G5V-2-H1 DC5"
    pads = {p.GetNumber(): p for p in relay.Pads()}
    assert len(pads) == 8
    for y, row in zip(
        (32, 39.62, 44.70, 49.78), (("1", "16"), ("4", "13"), ("6", "11"), ("8", "9")), strict=True
    ):
        for x, pin in zip((80, 87.62), row, strict=True):
            pad = pads[pin]
            assert k.ToMM(pad.GetPosition()) == (x, y)
            assert k.ToMM(pad.GetDrillSize()) == (1, 1)
            assert (pad.GetShape() == k.PAD_SHAPE_RECT) == (pin == "1")


def shunt_lands():
    """Vishay 30100, WSL0805 row. Check the library and fitted instance separately."""
    board = k.LoadBoard(str(design.POWER / "power.kicad_pcb"))
    fitted = board.FindFootprintByReference("R39")
    lib = k.FootprintLoad(str(design.POWER / "RMX_C12.pretty"), "WSL0805_40m")
    assert fitted.GetValue() == "0.040R 1%" and fitted.GetLayerName() == "F.Cu"
    for fp in (lib, fitted):
        assert len(list(fp.Pads())) == 2
        for pin, x, net in (("1", -0.76, "/LIMITED5"), ("2", 0.76, "/INSERT5")):
            pad = fp.FindPadByNumber(pin)
            assert k.ToMM(pad.GetSize()) == (1.02, 1.27)
            assert k.ToMM(pad.GetPosition() - fp.GetPosition()) == (x, 0)
            assert pad.GetShape() == k.PAD_SHAPE_RECT
            assert all(pad.IsOnLayer(layer) for layer in (k.F_Cu, k.F_Mask, k.F_Paste))
            if fp is fitted:
                assert pad.GetNetname() == net
    assert k.ToMM(fitted.GetPosition()) == (46, 41.2)


def usb_lands():
    """GCT USB4125 layout in component view. Tabs are hand soldered after reflow."""
    pcb = k.LoadBoard(str(design.POWER / "power.kicad_pcb"))
    fitted = pcb.FindFootprintByReference("J1")
    lib = k.FootprintLoad(str(design.POWER / "RMX_C12.pretty"), "USB4125_GF_A_0190_HandShell")
    assert k.ToMM(pcb.GetDesignSettings().GetBoardThickness()) == 1.6
    assert fitted.GetValue() == "USB4125-GF-A-0190" and fitted.GetLayerName() == "F.Cu"
    assert k.ToMM(fitted.GetPosition()) == (23.5, 3.4)
    assert abs(fitted.GetOrientationDegrees()) == 180
    lib.SetOrientationDegrees(180)
    contacts = {
        "A12": (-2.75, 0.8, "GND"),
        "A9": (-1.52, 0.76, "USB5"),
        "B5": (-0.5, 0.7, "CC2"),
        "A5": (0.5, 0.7, "CC1"),
        "B9": (1.52, 0.76, "USB5"),
        "B12": (2.75, 0.8, "GND"),
    }
    for fp in (lib, fitted):
        stakes = {(x, y) for x in (-4.32, 4.32) for y in (-0.8, 3)}
        seen = set()
        for p in fp.Pads():
            pin = p.GetNumber()
            position = k.ToMM(p.GetPosition() - fp.GetPosition())
            assert p.IsOnLayer(k.F_Cu) and p.IsOnLayer(k.F_Mask) and not p.IsOnLayer(k.B_Paste)
            if pin == "S1":
                stakes.remove(position)
                assert k.ToMM(p.GetSize()) == (1.1, 1.7)
                assert k.ToMM(p.GetDrillSize()) == (0.6, 1.2)
                assert p.GetDrillShape() == k.PAD_DRILL_SHAPE_OBLONG
                assert p.GetAttribute() == k.PAD_ATTRIB_PTH
                assert not p.IsOnLayer(k.F_Paste) and p.IsOnLayer(k.B_Cu) and p.IsOnLayer(k.B_Mask)
                net = "GND"
            else:
                x, width, net = contacts[pin]
                assert pin not in seen and position == (x, 3.08)
                assert k.ToMM(p.GetSize()) == (width, 1.2)
                assert p.GetAttribute() == k.PAD_ATTRIB_SMD and p.IsOnLayer(k.F_Paste)
                seen.add(pin)
            if fp is fitted:
                assert p.GetNetname() == "/" + net
        assert not stakes and seen == contacts.keys()


if __name__ == "__main__":
    usb_lands()
    shunt_lands()
    relay_lands()
    with tempfile.TemporaryDirectory() as tmp:
        save = sys.argv[1:] == ["--save"]
        out = Path(tmp if save else sys.argv[1])
        print(json.dumps(run(out, save, "C37", design.ROOT, design.POWER, design.VALUES, design.pcb)))
