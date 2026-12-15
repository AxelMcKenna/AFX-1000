"""Read the finished board holes and nearest pad bounding boxes using KiCad 9."""

import json
import math
from pathlib import Path

import pcbnew

BASE = Path(__file__).resolve().parent
BOARDS = {
    "A": ("c42/audio/insert.kicad_pcb", 222, 33),
    "W": ("c40/power/power.kicad_pcb", 12, 2.7),
    "P": ("c21/controller/panel.kicad_pcb", 0, 0),  # Already in case coordinates.
}


def extract(path, dx, dy):
    pcb = pcbnew.LoadBoard(str(BASE / path))
    assert pcb.GetDesignSettings().GetBoardThickness() == 1_600_000
    pads, holes = [], []
    for item in pcb.GetDrawings():
        if item.GetLayerName() == "Edge.Cuts" and item.GetShape() == pcbnew.SHAPE_T_CIRCLE:
            holes.append((*item.GetCenter(), item.GetRadius() * 2))
    for footprint in pcb.GetFootprints():
        for pad in footprint.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                if pad.GetDrillSize().x > 2_000_000:
                    assert pad.GetDrillSize().x == pad.GetDrillSize().y
                    holes.append((*pad.GetPosition(), pad.GetDrillSize().x))
                continue
            pads.append((footprint.GetReference(), pad.GetBoundingBox()))
    result = []
    for x, y, diameter in sorted(holes):
        assert diameter == 3_200_000
        distance, ref = min(
            (
                math.hypot(max(0, a.GetX() - x, x - a.GetRight()), max(0, a.GetY() - y, y - a.GetBottom())),
                name,
            )
            for name, a in pads
        )
        result.append(
            dict(
                x=round(x / 1e6 + dx, 6),
                y=round(y / 1e6 + dy, 6),
                pad=ref,
                pad_radius_mm=math.floor(distance / 1000) / 1000,
            )
        )
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print(json.dumps({key: extract(*args) for key, args in BOARDS.items()}))
