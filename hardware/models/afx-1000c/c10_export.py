"""Read back the KiCad layout master. Run with KiCad 9's pcbnew Python."""

import csv
import json

import pcbnew as k
from c10_controller import DEST, outline
from c10_costs import groups

b = k.LoadBoard(str(DEST / "panel.kicad_pcb"))
smt = {p["ref"] for _, placements in groups() for p in placements}


def xy(item):
    return [round(v, 4) for v in k.ToMM(item.GetPosition())]


def pad(fp, n):
    return xy(fp.FindPadByNumber(str(n)))


report = {}
manual = 0
with (DEST / "positions.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for fp in sorted(b.GetFootprints(), key=lambda item: item.GetReference()):
        ref = fp.GetReference()
        x, y = xy(fp)
        report[ref] = dict(
            x=x,
            y=y,
            deg=fp.GetOrientationDegrees(),
            face=fp.GetLayerName(),
            pin1=None if ref.startswith("H") else pad(fp, 1),
        )
        if ref in smt:
            assert fp.GetLayer() == k.F_Cu
            # Origin is the bounding rectangle's lower left. Gerbers must use this same datum.
            w.writerow([ref, f"{x - 4:.4f}mm", f"{153 - y:.4f}mm", "Top", fp.GetOrientationDegrees() % 360])
        elif ref[0] in "PJASD":
            manual += sum(p.GetAttribute() == k.PAD_ATTRIB_PTH for p in fp.Pads())
        if ref == "A1":
            assert pad(fp, 1) == [192.24, 42] and pad(fp, 40) == [177, 42] and pad(fp, 20) == [192.24, 90.26]
        if ref.startswith("J"):
            assert (pad(fp, 2)[0] - pad(fp, 1)[0], pad(fp, 2)[1] - pad(fp, 1)[1]) == (
                (-2.5, 0) if ref in ("J2", "J4") else (0, -2.5)
            )
# The lid, PCB edge reliefs and manufacturing coordinate origin share a datum.
edges = {
    frozenset([k.ToMM(s.GetStart()), k.ToMM(s.GetEnd())])
    for s in b.GetDrawings()
    if s.GetLayer() == k.Edge_Cuts
}
assert edges == {frozenset([a, c]) for a, c in zip(outline, outline[1:] + outline[:1])}
assert k.ToMM(b.GetDesignSettings().GetAuxOrigin()) == (4, 153)
lengths = {}
for signal in ["ADC_L", "ADC_R", "DAC_L", "DAC_R", "SCLK", "SDA", "SCL", "SELECT_N", "VIN5", "+5V"]:
    items = [t for t in b.Tracks() if t.GetNetname() == "/" + signal]
    lengths[signal] = dict(
        mm=round(sum(k.ToMM(t.GetLength()) for t in items if not isinstance(t, k.PCB_VIA)), 2),
        vias=sum(isinstance(t, k.PCB_VIA) for t in items),
    )
stats = dict(
    route_totals=lengths,
    components=report,
    hand_joints=manual,
    top_smt=len(smt),
    copper_layers=b.GetCopperLayerCount(),
    vias=sum(isinstance(t, k.PCB_VIA) for t in b.Tracks()),
    track_mm=round(sum(k.ToMM(t.GetLength()) for t in b.Tracks() if not isinstance(t, k.PCB_VIA)), 1),
)
(DEST / "layout.json").write_text(json.dumps(stats, indent=2) + "\n")
print({key: value for key, value in stats.items() if key != "components"})
