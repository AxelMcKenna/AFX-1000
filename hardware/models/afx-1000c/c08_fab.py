"""Inspect saved boards with the system Python and KiCad 9 pcbnew bindings."""

import json
from pathlib import Path

import pcbnew as pcb

for folder, stem, side in [("audio", "insert", 100), ("tile", "tile", 80)]:
    root = Path(__file__).resolve().parent / "c08" / folder
    board = pcb.LoadBoard(str(root / (stem + ".kicad_pcb")))
    height = side if folder == "audio" else 64
    outline = [(0, 0), (side, 0), (side, height), (0, height)]
    expected = {frozenset([a, b]) for a, b in zip(outline, outline[1:] + outline[:1])}
    actual = [
        frozenset([pcb.ToMM(e.GetStart()), pcb.ToMM(e.GetEnd())])
        for e in board.GetDrawings()
        if e.GetLayer() == pcb.Edge_Cuts
    ]
    assert len(actual) == 4 and set(actual) == expected
    holes = {pcb.ToMM(fp.GetPosition()) for fp in board.GetFootprints() if fp.GetReference().startswith("H")}
    assert holes == {(x, y) for x in (4, side - 4) for y in (4, height - 4)}
    positions = {}
    tracks = list(board.Tracks())
    vias = [t for t in tracks if isinstance(t, pcb.PCB_VIA)]
    assert vias and board.GetCopperLayerCount() == (4 if folder == "audio" else 2)
    assert all(pcb.ToMM(t.GetDrillValue()) >= 0.3 for t in vias)
    planes = {(z.GetLayer(), z.GetNetname()) for z in board.Zones() if z.IsFilled()}
    assert planes == (
        {(pcb.In1_Cu, "/GND"), (pcb.In2_Cu, "/+5V")}
        if folder == "audio"
        else {(pcb.F_Cu, "/GND"), (pcb.B_Cu, "/GND")}
    )
    if folder == "audio":
        for name in ("/PAD_L", "/PAD_R", "/FB_L", "/FB_R", "/LINE_L", "/LINE_R"):
            segments = [t for t in tracks if t.GetNetname() == name]
            assert segments and all(
                t.GetLayer() == pcb.F_Cu and not isinstance(t, pcb.PCB_VIA) for t in segments
            )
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
        board_mm=[side, height],
        copper_layers=board.GetCopperLayerCount(),
        through_vias=len(vias),
        via_centres_within_0_30_mm_of_smd_mask_boxes=0,
        placements_mm=dict(sorted(positions.items())),
    )
    (root / "layout.json").write_text(json.dumps(data, indent=2) + "\n")
    print(stem, len(positions), len(vias))
