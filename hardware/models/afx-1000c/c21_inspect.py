"""C21 routing diff, termination checks and searchable assembly drawing with KiCad 9."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c11.audit.screen import hole_clearance
from c11.inspect_pcb import audit, rows
from c19_assembly import board
from verify_c12 import harness

ROOT = Path(__file__).resolve().parent
PANEL = ROOT / "c21/controller/panel"


def inspect(out):
    report = audit(PANEL, (4, 153), 2, out)
    b = k.LoadBoard(str(PANEL.with_suffix(".kicad_pcb")))
    old = k.LoadBoard(str(ROOT / "c12/controller/panel.kicad_pcb"))

    def pads(b):
        return sorted(
            (
                f.GetReference(),
                f.GetValue(),
                f.GetLayerName(),
                p.GetNumber(),
                p.GetNetname(),
                k.ToMM(p.GetPosition()),
                k.ToMM(p.GetSize()),
                k.ToMM(p.GetDrillSize()),
                p.GetOrientationDegrees(),
                p.GetShape(),
            )
            for f in b.GetFootprints()
            for p in f.Pads()
        )

    assert pads(old) == pads(b)

    def routes(b):
        fixed = []
        feeds = {}
        for t in b.GetTracks():
            net = t.GetNetname()
            if isinstance(t, k.PCB_VIA):
                fixed.append((net, "via", k.ToMM(t.GetPosition()), t.GetDrillValue(), t.GetWidth(0)))
            else:
                key = (net, t.GetLayerName(), k.ToMM(t.GetStart()), k.ToMM(t.GetEnd()))
                if net in ("/+5V", "/VIN5"):
                    assert key not in feeds
                    feeds[key] = (t.GetWidth(), t.GetLength())
                else:
                    fixed.append((*key, t.GetWidth()))
        return sorted(fixed), feeds

    before, a = routes(old)
    after, z = routes(b)
    assert before == after and z.keys() <= a.keys() and all(z[t][0] >= a[t][0] for t in z)
    assert all(k.ToMM(a[t][1]) < 0.08 for t in a.keys() - z.keys())
    report.update(
        widened_tracks=sum(a[t] != z[t] for t in z),
        removed_short_segments=len(a) - len(z),
        unchanged_tracks_and_vias=len(before),
    )
    fp = {f.GetReference(): f for f in b.GetFootprints()}
    report["min_plated_hole_to_other_trace_mm"] = hole_clearance(
        fp, [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)]
    )
    assert "AFX-1000C    C21" in " ".join(t.GetText() for t in b.GetDrawings() if isinstance(t, k.PCB_TEXT))
    power = k.LoadBoard(str(ROOT / "c14/power/power.kicad_pcb"))
    pads_w = power.FindFootprintByReference("J4").Pads()
    assert [k.ToMM(p.GetDrillSize().x) for p in pads_w] == [0.95] * 4
    return report


def drawing():
    boards = [
        board("c19/audio/insert", 100, 100),
        board("c14/power/power", 94, 58),
        board("c21/controller/panel", 326, 149),
    ]
    assert [len(b["parts"]) for b in boards] == [134, 38, 193]
    nets = {
        key: {ref: {p[0]: p[-1] for p in part["pads"]} for ref, part in b["parts"].items()}
        for key, b in zip("AWP", boards)
    }
    harness(nets)
    assert nets["W"]["J24"]["2"].startswith("unconnected")
    for row in rows(ROOT / "c21/power-parts.csv"):
        part = boards[1]["parts"][row["Reference"]]
        part.update(value=row["Part_or_value"], note=row["Note"])
    data = json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
    template = (
        (ROOT / "c19_locator.html")
        .read_text()
        .replace("C19 assembly map", "C21 assembly map")
        .replace("C19 &nbsp; ·", "C21 &nbsp; ·")
        .replace("C12 controller", "C21 controller")
    )
    return template.replace("/*BOARD_DATA*/null", data)


if __name__ == "__main__":
    if sys.argv[1:] == ["--draw"]:
        (ROOT / "c21/assembly.html").write_text(drawing())
    else:
        print(json.dumps(inspect(Path(sys.argv[1]))))
        assert (ROOT / "c21/assembly.html").read_text() == drawing()
