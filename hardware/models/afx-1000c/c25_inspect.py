"""Audit the C25 timing island against the PCB and the C24 baseline."""

import json
import sys
import tempfile
from pathlib import Path

import pcbnew as k
from c22_inspect import drawing, inspect
from c25_design import POWER, ROOT, previous

EXPECTED = {
    "U5": "BOOST_EN GND TSET DIV STAR5 ARMED",
    "U6": "STAR5 GND FAULT_N CLEAR_N STAR5 ARMED",
    "U7": "READY GND STAR5 CT UV STAR5",
    "R8": "STAR5 READY",
    "R10": "TSET GND",
    "R13": "STAR5 CT",
    "R14": "STAR5 UV",
    "R19": "STAR5 DIV",
    "R20": "DIV GND",
    "R21": "UV GND",
    "C10": "STAR5 GND",
    "C11": "STAR5 GND",
    "C19": "STAR5 GND",
}


def run(out, save=False):
    report = inspect(
        out, save, root=ROOT, changes=previous.previous.materials(), service_count=50, replaced=EXPECTED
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
    assert {r for r in prior if prior[r] != pads[r]} == {r for r in prior if r[0] in EXPECTED}
    assert set(pads) - set(prior) == {("U5", "6"), ("R21", "1"), ("R21", "2")} | {
        (r, str(i)) for r in ("U6", "U7") for i in range(1, 7)
    }
    for ref, expected in EXPECTED.items():
        for i, n in enumerate(expected.split(), 1):
            assert pads[ref, str(i)][2] == "/" + n
    for ref, x, y in (("U5", 6.3625, 43.05), ("U6", 15.7625, 43.05), ("U7", 17.1375, 36.45)):
        assert pads[ref, "1"][:2] == ((x, y), (1.325, 0.6))

    def routing(brd):
        return {
            (t.GetNetname(), t.GetLayer(), k.ToMM(t.GetStart()), k.ToMM(t.GetEnd()), t.GetWidth())
            for t in brd.GetTracks()
        }

    before, after = routing(old), routing(b)
    common = {"/STAR5", "/GND", "/CLEAR_N", "/READY", "/FAULT_N"}
    assert {t[0] for t in before - after} == common | {"/TIME_REF", "/HOLD", "/TIME_IN", "/DELAY"}
    assert {t[0] for t in after - before} == common | {"/TSET", "/ARMED", "/DIV", "/BOOST_EN", "/UV", "/CT"}
    for name in ("TSET", "ARMED", "DIV", "UV", "CT"):
        tracks = [t for t in b.GetTracks() if t.GetNetname() == "/" + name]
        assert tracks and all(t.GetLayer() == k.F_Cu and not isinstance(t, k.PCB_VIA) for t in tracks)
        report[name + "_mm"] = round(sum(k.ToMM(t.GetLength()) for t in tracks), 4)
    assert report["TSET_mm"] < 3 and report["DIV_mm"] < 5
    page = drawing(ROOT, 57)
    if save:
        (ROOT / "assembly.html").write_text(page)
    assert (ROOT / "assembly.html").read_text() == page
    print(json.dumps(report))


if __name__ == "__main__":
    if sys.argv[1:] == ["--save"]:
        with tempfile.TemporaryDirectory() as d:
            run(Path(d), True)
    else:
        run(Path(sys.argv[1]))
