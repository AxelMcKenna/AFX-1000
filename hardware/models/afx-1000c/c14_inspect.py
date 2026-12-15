"""Inspect actual PCB masters via KiCad 9 pcbnew."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c11.audit.screen import hole_clearance
from c11.inspect_pcb import audit
from c14_design import BOARDS, ROOT, VALUES


def inspect(out):
    result = {}
    for name, src in BOARDS.items():
        path = ROOT / src.name / name
        origin, layers = ((0, 58), 2) if name == "power" else ((0, 0), 4)
        result[name] = audit(path, origin, layers, out)
        b = k.LoadBoard(str(path.with_suffix(".kicad_pcb")))
        fp = {f.GetReference(): f for f in b.GetFootprints()}
        assert {r: fp[r].GetValue() for r in VALUES[name]} == VALUES[name]
        old = k.LoadBoard(str(src / (name + ".kicad_pcb")))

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
            )

        def pads(board):
            return sorted(
                (
                    f.GetReference(),
                    p.GetNumber(),
                    p.GetNetname(),
                    k.ToMM(p.GetPosition()),
                    k.ToMM(p.GetSize()),
                    k.ToMM(p.GetDrillSize()),
                    f.GetLayerName(),
                )
                for f in board.GetFootprints()
                if f.GetReference() != "R59"
                for p in f.Pads()
            )

        assert pads(b) == pads(old)
        delta = routes(b)
        for t in routes(old):
            delta.remove(t)
        assert sorted(t[0] for t in delta) == (["/A24"] * 6 + ["/V24_SENSE"] if name == "insert" else [])
        result[name]["min_plated_hole_to_other_trace_mm"] = hole_clearance(
            fp, [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)]
        )
        result[name]["prior_routes_preserved"] = True
        if name == "insert":
            cap = fp["C54"]
            assert k.ToMM(cap.FindPadByNumber("1").GetPosition()) == (61, 17)
            assert k.ToMM(cap.FindPadByNumber("2").GetPosition()) == (63.5, 17)
            # Exclude graphics and text. Check every front pad against the can envelope.
            gaps = []
            for r, f in fp.items():
                if r == "C54":
                    continue
                for pad in f.Pads():
                    if not pad.IsOnLayer(k.F_Cu):
                        continue
                    box = pad.GetBoundingBox()
                    x = max(k.ToMM(box.GetLeft()) - 62.25, 0, 62.25 - k.ToMM(box.GetRight()))
                    y = max(k.ToMM(box.GetTop()) - 17, 0, 17 - k.ToMM(box.GetBottom()))
                    gaps.append(((x * x + y * y) ** 0.5 - 3.4, r))
            gap, ref = min(gaps)
            assert gap > 1
            result[name]["C54_max_body_to_other_pad_mm"] = [round(gap, 4), ref]
    return result


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1]))))
