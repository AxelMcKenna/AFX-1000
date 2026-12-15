"""Independent C27 pin, position and routing checks in KiCad 9."""

import json
import sys
import tempfile
from pathlib import Path

import pcbnew as k
from c22_inspect import drawing, inspect
from c25_inspect import EXPECTED as BASE
from c27_design import POWER, ROOT, previous


def run(out, save):
    changes = previous.previous.previous.previous.materials()
    changes.update(R3="60.4k 1%", R8="12k 1%")
    result = inspect(out, save, root=ROOT, changes=changes, service_count=84, replaced=BASE)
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
    assert {r for r in prior if prior[r] != pads[r]} == {("U8", n) for n in ("2", "3", "10")} | {
        ("U13", str(i)) for i in range(1, 6)
    }
    assert set(pads) - set(prior) == {("U13", "6"), ("R34", "1"), ("R34", "2"), ("C34", "1"), ("C34", "2")}
    required = {
        "U8": "RESET_N PROTECTED READY_N BAD_N CUT - GND - UV_ARM ARM_N GND GND RESET_N PROTECTED",
        "U13": "READY GND DEADLINE ARM_N PROTECTED READY_N",
        "R34": "RUN DEADLINE",
        "C34": "DEADLINE GND",
    }
    for ref, nets in required.items():
        for i, n in enumerate(nets.split(), 1):
            actual = pads[ref, str(i)][2]
            assert actual.startswith("unconnected-") if n == "-" else actual == "/" + n

    def paths(board, name):
        return {
            (t.GetLayer(), k.ToMM(t.GetStart()), k.ToMM(t.GetEnd()), t.GetWidth())
            for t in board.GetTracks()
            if t.GetNetname() == "/" + name
        }

    for name in ("FB5", "SW_A", "SW_B", "FAULT_N", "BOOST_EN", "ARMED", "DIV", "TSET", "ILIM", "MAIN_ILM"):
        assert paths(b, name) == paths(old, name) and paths(b, name), name
    for name in (
        "OV_IN",
        "UV_IN",
        "UV_REF",
        "REF25",
        "REG_EN",
        "KILL",
        "BAD_N",
        "CUT",
        "ARM_N",
        "READY_N",
        "DEADLINE",
    ):
        tracks = [t for t in b.GetTracks() if t.GetNetname() == "/" + name]
        assert tracks
        if name in ("OV_IN", "UV_IN", "UV_REF", "REF25", "CUT"):
            assert all(t.GetLayer() == k.F_Cu and not isinstance(t, k.PCB_VIA) for t in tracks)
        result[name + "_mm"] = round(
            sum(k.ToMM(t.GetLength()) for t in tracks if not isinstance(t, k.PCB_VIA)), 4
        )
    page = drawing(ROOT, 91)
    if save:
        (ROOT / "assembly.html").write_text(page)
    assert (ROOT / "assembly.html").read_text() == page
    print(json.dumps(result))


if __name__ == "__main__":
    if sys.argv[1:] == ["--save"]:
        with tempfile.TemporaryDirectory() as d:
            run(Path(d), True)
    else:
        run(Path(sys.argv[1]), False)
