"""Check the reference and supervisor routes against C15 with KiCad 9 pcbnew."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c11.audit.screen import hole_clearance
from c11.inspect_pcb import audit
from c15_design import VALUE
from c16_design import AUDIO
from c16_design import prior as old


def inspect(out):
    changed = {
        "/VREF_2V5",
        "/REF_SENSE",
        "/A24",
        "/VMID",
        "/GND",
        "/+3V3",
        "/SHUNT",
        "/SHUNT_FB",
        "/MID_SENSE",
        "/V24_SENSE",
        "/MID_OK",
        "/SEND",
    }

    return compare(
        out,
        AUDIO,
        old.AUDIO,
        changed,
        {"R51", "R52", "R54", "R60", "R61", "R62", "R63", "R64", "U34", "U36", "C56"},
        {("U33", "3"), ("U32", "5"), ("R501", "1"), ("R53", "2")},
    )


def compare(out, audio, previous, changed, replaced, rewired, *, layers=4):
    path = audio / "insert"
    report = audit(path, (0, 0), layers, out)
    b = k.LoadBoard(str(path.with_suffix(".kicad_pcb")))
    prior = k.LoadBoard(str(previous / "insert.kicad_pcb"))

    def pads(board):
        return sorted(
            (
                f.GetReference(),
                p.GetNumber(),
                k.ToMM(p.GetPosition()),
                k.ToMM(p.GetSize()),
                k.ToMM(p.GetDrillSize()),
                f.GetLayerName(),
                None if (f.GetReference(), p.GetNumber()) in rewired else p.GetNetname(),
            )
            for f in board.GetFootprints()
            if f.GetReference() not in replaced
            for p in f.Pads()
        )

    def traces(board):
        return [
            (
                t.GetNetname(),
                t.GetLayerName(),
                k.ToMM(t.GetStart()),
                k.ToMM(t.GetEnd()),
                k.ToMM(t.GetWidth(k.F_Cu) if isinstance(t, k.PCB_VIA) else t.GetWidth()),
            )
            for t in board.GetTracks()
        ]

    assert pads(b) == pads(prior)

    def preserved(board):
        return sorted(t for t in traces(board) if t[0] not in changed)

    assert preserved(b) == preserved(prior)
    assert [t for t in traces(b) if t[0] == "/CT_LINE"] == [
        ("/CT_LINE", "F.Cu", (66.1375, 78.95), (68.05, 78.95), 0.2)
    ]
    fp = {f.GetReference(): f for f in b.GetFootprints()}
    assert fp["C55"].GetValue() == VALUE
    assert (
        fp["C55"].FindPadByNumber("1").GetNetname()
        == fp["U33"].FindPadByNumber("4").GetNetname()
        == "/CT_LINE"
    )
    report["min_plated_hole_to_other_trace_mm"] = hole_clearance(
        fp, [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)]
    )
    for ref in ("C51", "C54", "C500"):
        pad1, pad2 = [k.ToMM(fp[ref].FindPadByNumber(i).GetPosition()) for i in ("1", "2")]
        assert pad2 == (pad1[0] + 2.5, pad1[1])
        cx, cy = pad1[0] + 1.25, pad1[1]
        gaps = []
        for other, f in fp.items():
            if other == ref:
                continue
            for pad in f.Pads():
                if not pad.IsOnLayer(k.F_Cu):
                    continue
                box = pad.GetBoundingBox()
                dx = max(k.ToMM(box.GetLeft()) - cx, 0, cx - k.ToMM(box.GetRight()))
                dy = max(k.ToMM(box.GetTop()) - cy, 0, cy - k.ToMM(box.GetBottom()))
                gaps.append(((dx**2 + dy**2) ** 0.5 - 3.4, other))
        gap, neighbor = min(gaps)
        assert gap > 0.5, (ref, gap, neighbor)
        report[ref + "_max_body_to_other_pad_mm"] = [round(gap, 4), neighbor]
    report.update(changed_routing_nets=sorted(changed), CT_LINE_length_mm=1.9125)
    return report


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1]))))
