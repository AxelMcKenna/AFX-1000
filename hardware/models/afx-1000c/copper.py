"""Collect process and routing data from the saved board using KiCad 9 pcbnew."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import pcbnew as k

root = Path(__file__).parent
if sys.argv[1:] in (["c04"], ["c06"]):
    root = root / sys.argv[1]
    source = root
elif not sys.argv[1:]:
    source = root / "power"
else:
    raise SystemExit("usage: copper.py [c04|c06]")
board = k.LoadBoard(str(source / "afx1000c.kicad_pcb"))
assert board.GetCopperLayerCount() == 4
layers = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
length = defaultdict(lambda: defaultdict(float))
widths = defaultdict(list)
vias = defaultdict(int)
hits = []
pads = defaultdict(list)
for p in board.GetPads():
    if p.GetAttribute() == k.PAD_ATTRIB_SMD:
        pads[p.GetNetname()].append(p)
for track in board.Tracks():
    net = track.GetNetname()
    if isinstance(track, k.PCB_VIA):
        vias[net] += 1
        point = track.GetPosition()
        for pad in pads[net]:
            if pad.HitTest(point):
                hits.append(
                    [
                        net,
                        pad.GetParentFootprint().GetReference(),
                        pad.GetNumber(),
                        "F.Cu" if pad.IsOnLayer(k.F_Cu) else "B.Cu",
                        k.ToMM(point.x),
                        k.ToMM(point.y),
                        k.ToMM(track.GetDrillValue()),
                    ]
                )
    else:
        length[net][board.GetLayerName(track.GetLayer())] += track.GetLength() / 1e6
        widths[net].append(k.ToMM(track.GetWidth()))
with (root / "via-in-pad.csv").open("w") as f:
    csv.writer(f, lineterminator="\n").writerows(
        [["net", "reference", "pad", "layer", "x_mm", "y_mm", "drill_mm"], *sorted(hits)]
    )
with (root / "copper.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        ["net", "through_vias", "min_trace_mm", "max_trace_mm", *(l + "_trace_length_mm" for l in layers)]
    )
    for n in sorted(vias.keys() | length.keys()):
        w.writerow(
            [
                n,
                vias[n],
                min(widths[n], default=""),
                max(widths[n], default=""),
                *(round(length[n][l], 3) for l in layers),
            ]
        )
print(sum(vias.values()), "vias,", len(hits), "via centres intersecting SMD pads")
