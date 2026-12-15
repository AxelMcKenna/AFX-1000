"""Compare both insert masters with KiCad's board reader."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c11.audit.screen import hole_clearance
from c11.inspect_pcb import audit
from c13_design import AUDIO, PREVIOUS


def inspect(out):
    path = AUDIO / "insert"
    result = audit(path, (0, 0), 4, out)
    b = k.LoadBoard(str(path.with_suffix(".kicad_pcb")))
    old = k.LoadBoard(str(PREVIOUS / "audio/insert.kicad_pcb"))

    def placement(board):
        return {
            f.GetReference(): (k.ToMM(f.GetPosition()), f.GetOrientationDegrees(), f.GetLayerName())
            for f in board.GetFootprints()
        }

    def pads(board):
        return sorted(
            (
                f.GetReference(),
                p.GetNumber(),
                p.GetNetname(),
                k.ToMM(p.GetPosition()),
                k.ToMM(p.GetSize()),
                k.ToMM(p.GetDrillSize()),
            )
            for f in board.GetFootprints()
            for p in f.Pads()
            if f.GetReference() != "D24"
        )

    def routes(board):
        return sorted(
            (
                t.GetNetname(),
                t.GetLayerName(),
                k.ToMM(t.GetStart()),
                k.ToMM(t.GetEnd()),
                k.ToMM(t.GetWidth(k.F_Cu) if isinstance(t, k.PCB_VIA) else t.GetWidth()),
            )
            for t in board.GetTracks()
            if t.GetNetname() not in ("/A24", "/VIN24")
        )

    assert placement(b) == placement(old) and pads(b) == pads(old) and routes(b) == routes(old)
    fp = {f.GetReference(): f for f in b.GetFootprints()}
    diode = fp["D24"]
    assert diode.GetValue() == "STPS2L40AF" and diode.GetFPIDAsString() == "RMX_C13:STPS2L40AF"
    assert len(list(diode.Pads())) == 2
    for i, x, n in [("1", 58.84, "/A24"), ("2", 63.16, "/VIN24")]:
        pad = diode.FindPadByNumber(i)
        assert pad.GetNetname() == n and k.ToMM(pad.GetPosition()) == (x, 11)
        assert k.ToMM(pad.GetSize()) == (1.20, 1.52) and pad.GetShape() == k.PAD_SHAPE_RECT
        assert all(pad.IsOnLayer(side) for side in (k.F_Cu, k.F_Paste, k.F_Mask))
    result["min_plated_hole_to_other_trace_mm"] = hole_clearance(
        fp, [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)]
    )
    result["unchanged_placements"] = True
    result["tracks_unchanged_except_supply"] = True
    result["D24_cathode"] = "1 / A24"
    return result


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1]))))
