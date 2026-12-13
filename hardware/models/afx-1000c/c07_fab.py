"""Inspect saved boards with the system Python and KiCad 9 pcbnew bindings."""

import json
from pathlib import Path

import pcbnew as pcb

for folder, stem, side in [("audio", "insert", 100), ("tile", "tile", 80)]:
    root = Path(__file__).resolve().parent / "c07" / folder
    board = pcb.LoadBoard(str(root / (stem + ".kicad_pcb")))
    positions = {}
    tracks = list(board.Tracks())
    vias = [t for t in tracks if isinstance(t, pcb.PCB_VIA)]
    assert vias and board.GetCopperLayerCount() == 4
    assert all(pcb.ToMM(t.GetDrillValue()) >= 0.3 for t in vias)
    assert {z.GetNetname() for z in board.Zones() if z.IsFilled()} == {
        "/GND",
        "/+5V" if folder == "audio" else "/+3V3",
    }
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if not ref.startswith("H"):
            positions[ref] = list(pcb.ToMM(fp.GetPosition()))
        for pad in fp.Pads():
            if pad.GetAttribute() != pcb.PAD_ATTRIB_SMD or not pad.IsOnLayer(pcb.F_Mask):
                continue
            # Includes U1's unnumbered exposed-pad mask aperture on the tile.
            box = pad.GetBoundingBox()
            box.Inflate(pcb.FromMM(0.30))
            assert not any(box.Contains(v.GetPosition()) for v in vias), (ref, pad.GetNumber())
    assert set(positions) == {p["ref"] for p in json.loads((root / "components.json").read_text())}
    data = dict(
        board_mm=[side, side],
        copper_layers=4,
        through_vias=len(vias),
        via_centres_within_0_30_mm_of_smd_mask_boxes=0,
        placements_mm=dict(sorted(positions.items())),
    )
    (root / "layout.json").write_text(json.dumps(data, indent=2) + "\n")
    print(stem, len(positions), len(vias))
