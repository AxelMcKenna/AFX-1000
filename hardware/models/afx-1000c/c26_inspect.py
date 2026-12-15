"""Independent C26 pin, position and routing checks in KiCad 9."""

import json
import sys
import tempfile
from pathlib import Path

import pcbnew as k
from c22_inspect import drawing, inspect
from c25_inspect import EXPECTED as BASE
from c26_design import POWER, ROOT, previous


def run(out, save):
    changes = previous.previous.previous.materials()
    changes.update(R3="60.4k 1%", R8="12k 1%")
    result = inspect(out, save, root=ROOT, changes=changes, service_count=82, replaced=BASE)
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
    assert {r for r in prior if prior[r] != pads[r]} == {("R16", "1"), ("R16", "2"), ("U4", "6")}
    assert pads["U4", "6"][:2] == prior["U4", "6"][:2]
    required = {
        "U8": "RESET_N GND GND BAD_N CUT - GND - UV_ARM READY_N GND GND RESET_N PROTECTED",
        "U9": "BAD_N OV_IN REF25 GND UV_IN UV_REF BAD_N PROTECTED",
        "U10": "GND GND PROTECTED PROTECTED REF25 REF25",
        "U11": "- KILL GND REG_EN PROTECTED",
        "U12": "- KILL GND DUMP PROTECTED",
        "U13": "- READY GND READY_N PROTECTED",
        "R22": "REG5 OV_IN",
        "R23": "OV_IN GND",
        "R24": "REG5 UV_IN",
        "R25": "UV_IN GND",
        "R26": "PROTECTED UV_IN",
        "R27": "UV_ARM UV_REF",
        "R28": "UV_REF GND",
        "R29": "PROTECTED BAD_N",
        "R30": "VANA REG_EN",
        "R31": "ON DUMP",
        "R32": "RUN RESET_N",
        "R33": "CUT KILL",
        "C23": "REF25 GND",
        "C24": "RESET_N GND",
        **{f"C{i}": "PROTECTED GND" for i in (20, 21, 22, 31, 32, 33)},
        **{f"C{i}": "REG5 GND" for i in range(25, 31)},
    }
    assert set(pads) - set(prior) == {
        (ref, str(i + 1)) for ref, nets in required.items() for i in range(len(nets.split()))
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
    for name in ("OV_IN", "UV_IN", "UV_REF", "REF25", "REG_EN", "KILL", "BAD_N", "CUT"):
        tracks = [t for t in b.GetTracks() if t.GetNetname() == "/" + name]
        assert tracks
        if name in ("OV_IN", "UV_IN", "UV_REF", "REF25", "CUT"):
            assert all(t.GetLayer() == k.F_Cu and not isinstance(t, k.PCB_VIA) for t in tracks)
        result[name + "_mm"] = round(
            sum(k.ToMM(t.GetLength()) for t in tracks if not isinstance(t, k.PCB_VIA)), 4
        )
    page = drawing(ROOT, 89)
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
