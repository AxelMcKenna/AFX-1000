"""Panel front-side component envelopes in the KiCad plot coordinate system."""

import json
from pathlib import Path

import pcbnew as k

board = k.LoadBoard(str(Path(__file__).resolve().parent / "c12/controller/panel.kicad_pcb"))
origin = board.GetDesignSettings().GetAuxOrigin()
assert k.ToMM(origin) == (4.0, 153.0)
bounds = {}
for f in board.GetFootprints():
    rect = f.GetBoundingBox(False, False)
    bounds[f.GetReference()] = [
        k.ToMM(rect.GetLeft()) - 4,
        153 - k.ToMM(rect.GetBottom()),
        k.ToMM(rect.GetRight()) - 4,
        153 - k.ToMM(rect.GetTop()),
    ]
print(json.dumps(bounds))
