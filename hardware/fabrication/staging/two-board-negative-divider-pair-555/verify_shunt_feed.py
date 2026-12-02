"""Measure the shunt's independent power path in memory with KiCad."""
import hashlib
import json
from pathlib import Path
import pcbnew

def connected_pads(board):
    board.BuildConnectivity()
    source = board.FindFootprintByReference("N_R69").FindPadByNumber("1")
    return sorted({f"{p.GetParentFootprint().GetReference()}:{p.GetNumber()}"
                   for p in board.GetConnectivity().GetConnectedItems(source)
                   if isinstance(p, pcbnew.PAD)})

def verify(pcb, definition):
    board = pcbnew.LoadBoard(str(pcb))
    before = connected_pads(board)
    route = json.loads(definition.read_text())["routes"][0]
    assert route["ends"] == ["N_R69:1", "N_C10:2"]
    layer, points = route["paths"][0]
    # Cut only the segment touching the element-facing edge of the shunt.
    endpoints = {tuple(round(v * 1e6) for v in p) for p in points[:2]}
    matches = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"
               and t.GetNetname() == route["net"] and board.GetLayerName(t.GetLayer()) == layer
               and {tuple(t.GetStart()), tuple(t.GetEnd())} == endpoints]
    assert len(matches) == 1
    cut = matches[0].m_Uuid.AsString()
    board.Remove(matches[0])
    # Keep the detached track owned by Python while KiCad rebuilds connectivity.
    matches[0].thisown = True
    after = connected_pads(board)
    expected = {"P_J2:3", "N_J2:1", "N_R69:1"}
    if set(after) != expected:
        raise ValueError(f"Unexpected shunt group with the controller takeoff cut: {after}")
    return {"board_sha256": hashlib.sha256(pcb.read_bytes()).hexdigest(),
            "kicad_version": pcbnew.GetBuildVersion(), "cut_segment": cut,
            "before_cut": before, "with_controller_takeoff_cut": after}


if __name__ == "__main__":
    stage = Path(__file__).resolve().parent
    result = verify(stage / "power_protection.kicad_pcb",
                    stage.parent / "two-board-controller-reference-501" / "layout.json")
    print(json.dumps(result, indent=2))
