"""C24 independent placement, pin and previous-layout checks with KiCad 9."""

import json
import sys
import tempfile
from pathlib import Path

import pcbnew as k
from c22_inspect import drawing, inspect
from c24_design import POWER, ROOT, previous


def run(out, save):
    result = inspect(
        out, save, root=ROOT, changes=previous.materials(), service_count=47, rewired={("R14", "2")}
    )
    b = k.LoadBoard(str(POWER / "power.kicad_pcb"))
    old = k.LoadBoard(str(previous.POWER / "power.kicad_pcb"))

    def pins(board):
        return {
            (f.GetReference(), p.GetNumber()): (k.ToMM(p.GetPosition()), k.ToMM(p.GetSize()), p.GetNetname())
            for f in board.GetFootprints()
            for p in f.Pads()
            if p.GetNumber()
        }

    prior, pads = pins(old), pins(b)
    assert {r for r in prior if prior[r] != pads[r]} == {("R14", "2")}
    assert prior["R14", "2"][:2] == pads["R14", "2"][:2]
    assert {r for r, _ in pads.keys() - prior.keys()} == {"U5", "R19", "R20", "C19"}

    def nets(ref, count=2):
        return [pads[ref, str(i)][2].removeprefix("/") for i in range(1, count + 1)]

    assert nets("U5", 5) == ["CLEAR_N", "GND", "TIME_IN", "TIME_REF", "STAR5"]
    assert nets("R14") == ["HOLD", "TIME_IN"] and nets("U3", 14)[4] == "CLEAR_N"
    assert nets("R19") == ["STAR5", "TIME_REF"] and nets("R20") == ["TIME_REF", "GND"]
    assert nets("C19") == ["STAR5", "GND"] and nets("C11") == ["STAR5", "HOLD"]
    assert pads["U5", "1"][:2] == ((12.5375, 43.65), (1.325, 0.6))

    def routing(brd):
        return {
            (t.GetNetname(), t.GetLayer(), k.ToMM(t.GetStart()), k.ToMM(t.GetEnd()), t.GetWidth())
            for t in brd.GetTracks()
        }

    before, after = routing(old), routing(b)
    assert {row[0] for row in before - after} == {"/STAR5", "/CLEAR_N"}
    assert {row[0] for row in after - before} == {"/STAR5", "/CLEAR_N", "/GND", "/TIME_IN", "/TIME_REF"}
    for name in ("/TIME_REF", "/TIME_IN"):
        tracks = [t for t in b.GetTracks() if t.GetNetname() == name]
        assert all(t.GetLayer() == k.F_Cu and not isinstance(t, k.PCB_VIA) for t in tracks)
        result[name[1:] + "_mm"] = round(sum(t.GetLength() for t in tracks) / 1e6, 4)
    path = ROOT / "assembly.html"
    page = drawing(ROOT, 54)
    if save:
        path.write_text(page)
    assert path.read_text() == page
    print(json.dumps(result))


if __name__ == "__main__":
    if sys.argv[1:] == ["--save"]:
        with tempfile.TemporaryDirectory() as d:
            run(Path(d), True)
    else:
        run(Path(sys.argv[1]), False)
