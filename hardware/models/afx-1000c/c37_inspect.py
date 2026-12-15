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


if __name__ == "__main__":
    relay_lands()
    with tempfile.TemporaryDirectory() as tmp:
        save = sys.argv[1:] == ["--save"]
        out = Path(tmp if save else sys.argv[1])
        print(json.dumps(run(out, save, "C37", design.ROOT, design.POWER, design.VALUES, design.pcb)))
