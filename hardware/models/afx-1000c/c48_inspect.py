"""KiCad 9 panel comparison. Check nearest leads, plug and new terminal pair."""

import json
import math
import sys
from collections import Counter
from pathlib import Path

import pcbnew as k
from c11.inspect_pcb import audit
from c19_assembly import board

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c48"
PANEL = ROOT / "controller/panel"


def tracks(board):
    return Counter(
        (
            t.GetNetname(),
            t.GetLayerName(),
            tuple(t.GetStart()),
            tuple(t.GetEnd()),
            t.GetWidth(0) if isinstance(t, k.PCB_VIA) else t.GetWidth(),
            t.GetDrillValue() if isinstance(t, k.PCB_VIA) else 0,
        )
        for t in board.GetTracks()
    )


def pads(b):
    return sorted(
        (
            f.GetReference(),
            f.GetValue(),
            f.GetLayerName(),
            p.GetNumber(),
            p.GetNetname(),
            tuple(p.GetPosition()),
            tuple(p.GetSize()),
            tuple(p.GetDrillSize()),
            p.GetOrientationDegrees(),
            p.GetShape(),
        )
        for f in b.GetFootprints()
        if f.GetReference() != "C26"
        for p in f.Pads()
    )


def check(out, save):
    old = k.LoadBoard(str(BASE / "c21/controller/panel.kicad_pcb"))
    b = k.LoadBoard(str(PANEL.with_suffix(".kicad_pcb")))
    report = audit(PANEL, (4, 153), 2, out)
    first, second = tracks(old), tracks(b)
    assert first <= second
    # Each old switch track finishes on the midpoint of a new inner pad edge.
    # Check net, layer and width independently of the normal DRC.
    endpoints = {
        (t.GetNetname(), tuple(q))
        for t in b.GetTracks()
        if not isinstance(t, k.PCB_VIA) and t.GetLayer() == k.F_Cu and t.GetWidth() == 160000
        for q in [t.GetStart(), t.GetEnd()]
    }
    labels = [t for t in b.GetDrawings() if isinstance(t, k.PCB_TEXT) and "AFX-1000C    C48B" in t.GetText()]
    assert sorted(t.GetLayer() for t in labels) == sorted([k.F_SilkS, k.B_SilkS])
    count = 0
    for before, after in zip(pads(old), pads(b), strict=True):
        ref = before[0]
        if before[1] != "KH-6X6X5H-STM":
            assert before == after, ref
            continue
        key = b.FindFootprintByReference(ref)
        assert key.GetFPID().GetLibItemName() == "KH_6x6_5_9mm"
        assert before[:5] == after[:5] and before[7:] == after[7:]
        x, y = before[5]
        assert (before[4], (x, y)) in endpoints
        assert before[6] == (2000000, 1000000) and after[6] == (1000000, 1000000)
        assert after[5] == (x + (500000 if x > key.GetPosition().x else -500000), y)
        count += 1
    assert count == 116
    report.update(switch_lands=count, switch_pitch_mm=[9, 4.5])
    additions = second - first
    assert additions.total() == 5
    assert all(
        net in ("/+5V", "/GND") and layer == "F.Cu" and w == 1200000 and d == 0
        for net, layer, _, _, w, d in additions
    )
    report.update(inherited_routes=first.total(), new_segments=additions.total())
    cap = b.FindFootprintByReference("C26")
    assert cap.GetLayer() == k.B_Cu and cap.GetValue() == "16ZLH470MEFC8X11.5"
    pos, neg = [cap.FindPadByNumber(str(i)) for i in [1, 2]]
    assert pos.GetNetname() == "/+5V" and neg.GetNetname() == "/GND"
    assert pos.GetShape() == k.PAD_SHAPE_ROUNDRECT and neg.GetShape() == k.PAD_SHAPE_CIRCLE
    assert all(k.ToMM(p.GetDrillSize()) == (0.8, 0.8) for p in [pos, neg])
    a, c = k.ToMM(pos.GetPosition()), k.ToMM(neg.GetPosition())
    assert a == (147.9, 39.4) and c == (145.425126, 41.874874) and abs(math.dist(a, c) - 3.5) < 1e-6
    x, y = [(i + j) / 2 for i, j in zip(a, c, strict=True)]

    # Body diameter 8.5 max, radial misalignment allowance 0.5.
    def gap(left, right, top, bottom):
        return math.hypot(max(0, left - x, x - right), max(0, top - y, y - bottom)) - 4.75

    assert k.ToMM(b.FindFootprintByReference("J4").FindPadByNumber("1").GetPosition()) == (163.5, 46)
    plug = gap(153, 166.5, 42, 50)
    neighbours = []
    for f in b.GetFootprints():
        if f.GetReference() in ("C26", "J4"):
            continue
        for p in f.Pads():
            if p.GetDrillSize().x or p.IsOnLayer(k.B_Cu):
                r = p.GetBoundingBox()
                neighbours.append(
                    (
                        gap(*(k.ToMM(n) for n in (r.GetLeft(), r.GetRight(), r.GetTop(), r.GetBottom()))),
                        f.GetReference(),
                    )
                )
    near, ref = min(neighbours)
    assert plug > 1.5 and near > 2
    report.update(
        centre_mm=[x, y], guard_to_plug_mm=round(plug, 4), guard_to_other_land_mm=round(near, 4), nearest=ref
    )
    prefix, tail = (BASE / "c47/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(tail)
    fresh = board("c48/controller/panel", 326, 149)
    assert boards[2]["parts"].keys() | {"C26"} == fresh["parts"].keys()
    assert "Cable capacitor" in boards[2]["parts"]["J4"]["note"]
    boards[2]["parts"]["J4"]["note"] = ""
    for ref, part in boards[2]["parts"].items():
        if part["value"] == "KH-6X6X5H-STM":
            for i in [0, 2]:
                left, right = part["pads"][i : i + 2]
                assert left[3:5] == right[3:5] == [2, 1]
                left[1] = round(left[1] - 0.5, 5)
                right[1] = round(right[1] + 0.5, 5)
                left[3] = right[3] = 1.0
        assert part == fresh["parts"][ref], ref
    fresh["parts"]["J4"]["note"] = (
        "Unbroken 22 AWG leads only. Fit C26 on the controller. No cable capacitor."
    )
    boards[2] = fresh
    page = (
        prefix.replace("C47B + C45B", "C48B + C47B + C45B").replace("C21 controller", "C48B controller")
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + tail[n:]
    )
    if save:
        (ROOT / "assembly.html").write_text(page)
    assert page == (ROOT / "assembly.html").read_text()
    return report


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]), "--save" in sys.argv)))
