"""Read the finished board holes and nearest pad bounding boxes using KiCad 9."""

import json
import math
import re
import sys
from pathlib import Path

import pcbnew

BASE = Path(__file__).resolve().parent
BOARDS = {
    "A": ("c42/audio/insert.kicad_pcb", 222, 33),
    "W": ("c40/power/power.kicad_pcb", 12, 2.7),
    "P": ("c21/controller/panel.kicad_pcb", 0, 0),  # Already in case coordinates.
}


def extract(path, dx, dy, *, strict=False):
    pcb = pcbnew.LoadBoard(str(BASE / path))
    assert pcb.GetDesignSettings().GetBoardThickness() == 1_600_000
    if strict:
        loc = (BASE / "c10/mechanical/locations.scad").read_text()
        panel = json.loads(re.search(r"^panel=(.+);$", loc, re.M)[1])

        def rect(w, h):
            return [[0, 0], [w, 0], [w, h], [0, h]]

        outline = {222: rect(100, 100), 12: rect(94, 58), 0: panel}[dx]

        def edge(a, b):
            return sorted((tuple(a), tuple(b)))

        lines = [d for d in pcb.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
        assert all(d.GetShape() == pcbnew.SHAPE_T_SEGMENT for d in lines)
        assert sorted(edge(pcbnew.ToMM(d.GetStart()), pcbnew.ToMM(d.GetEnd())) for d in lines) == sorted(
            edge(a, b) for a, b in zip(outline, outline[1:] + outline[:1], strict=True)
        ), path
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
    # Test only the screw-bearing face. Planes can extend under the head.
    # Require an insulating fastener regardless of the trace distance.
    traces = []
    if strict:
        face = pcbnew.B_Cu if dx == 0 else pcbnew.F_Cu
        for t in pcb.GetTracks():
            if t.IsOnLayer(face):
                assert not isinstance(t, pcbnew.PCB_ARC)
                a, c = t.GetStart()
                d, e = t.GetEnd()
                traces.append(
                    (
                        a,
                        c,
                        d - a,
                        e - c,
                        (t.GetWidth(face) if isinstance(t, pcbnew.PCB_VIA) else t.GetWidth()) / 2,
                        t.GetNetname(),
                    )
                )

    def clearance(x, y):
        for a, c, u, v, r, name in traces:
            s = max(0, min(1, ((x - a) * u + (y - c) * v) / (u * u + v * v))) if u or v else 0
            yield math.hypot(x - a - s * u, y - c - s * v) - r, name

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
        if traces:
            gap, net = min(clearance(x, y))
            assert gap >= 3_200_000, (path, x, y, net, gap)
            result[-1].update(track=net, track_radius_mm=math.floor(gap / 1000) / 1000)
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if sys.argv[1:] in (["c46"], ["c47"]):
        BOARDS["A"] = (f"{sys.argv[1]}/audio/insert.kicad_pcb", 222, 33)
        BOARDS["W"] = ("c46/power/power.kicad_pcb", 12, 2.7)
    elif sys.argv[1:] not in ([], ["c42"]):
        raise ValueError("Unknown stack")
    print(
        json.dumps(
            {key: extract(*args, strict=sys.argv[1:] in (["c46"], ["c47"])) for key, args in BOARDS.items()}
        )
    )
