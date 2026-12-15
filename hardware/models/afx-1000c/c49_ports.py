"""Sense point pairs on W. C49 only changes value fields on C45B S2 copper."""

BOARDS = {"W": "c46/power/power"}
NETS = {
    "W.PROTECTED": "U1.5 C2.1",
    "W.STAR5": "U1.6 C4.1 C12.1 U4.5",
    "W.REG5": "U4.1 C14.1",
    "W.GND": "U1.8 C2.2 C4.2 U4.3 C12.2 C14.2 R15.2",
    "W.MAIN_ILM": "U1.9 R15.1",
}


if __name__ == "__main__":
    import json
    import sys

    import pcbnew

    board = pcbnew.LoadBoard(sys.argv[1])
    result = {}
    for ref in sys.argv[2:]:
        footprint = board.FindFootprintByReference(ref)
        assert footprint.GetLayer() == pcbnew.F_Cu
        for p in footprint.Pads():
            key = ref + "." + p.GetNumber()
            pos = p.GetPosition()
            result.setdefault(key, []).append([pos.x / 1e6, pos.y / 1e6, p.GetNetname().removeprefix("/")])
    print(json.dumps(result))
