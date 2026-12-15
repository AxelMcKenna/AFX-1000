"""Independent C29 pin, position and routing checks in KiCad 9."""

import json
import sys
import tempfile
from pathlib import Path

import c23_design
import pcbnew as k
from c22_inspect import drawing, inspect
from c25_inspect import EXPECTED as BASE
from c29_design import POWER, ROOT, previous


def run(out, save):
    changes = c23_design.materials()
    changes.update(R3="60.4k 1%", R8="12k 1%", R4="150k 1%")
    result = inspect(
        out,
        save,
        root=ROOT,
        changes=changes,
        service_count=91,
        rewired={("U1", "1")},
        replaced=set(BASE) | {"J3"},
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
    assert {r for r in prior if prior[r] != pads[r]} == {("J3", "1"), ("J3", "2"), ("R24", "1")}
    assert set(pads) - set(prior) == {
        (ref, str(i)) for ref, count in [("U15", 6), ("R38", 2), ("C35", 2)] for i in range(1, count + 1)
    }
    for pin in ("1", "2"):
        (x, y), size, _ = prior["J3", pin]
        assert pads["J3", pin][:2] == ((x, round(y + 4.3, 3)), size)
    required = {
        "U15": "REG5 GND REG5 - INSERT_ILIM INSERT5",
        "R38": "INSERT_ILIM GND",
        "C35": "INSERT5 GND",
        "J3": "INSERT5 GND",
        "R24": "INSERT5 UV_IN",
        "R22": "REG5 OV_IN",
        "U8": "RESET_N PROTECTED READY_N BAD_N CUT - GND - UV_ARM ARM_N GND GND ARM_KEEP PROTECTED",
        "U13": "READY GND DEADLINE ARM_N PROTECTED READY_N",
        "R34": "RUN FILTERED_RUN",
        "R35": "FILTERED_RUN DEADLINE",
        "R36": "ON MAIN_EN",
        "R37": "STAR5 ARM_KEEP",
        "U14": "GND DEADLINE FILTERED_RUN",
        "C34": "FILTERED_RUN GND",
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
        "INSERT5",
        "INSERT_ILIM",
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
        "FILTERED_RUN",
        "ARM_KEEP",
        "MAIN_EN",
    ):
        tracks = [t for t in b.GetTracks() if t.GetNetname() == "/" + name]
        assert tracks
        if name in ("OV_IN", "UV_IN", "UV_REF", "REF25", "CUT"):
            assert all(t.GetLayer() == k.F_Cu and not isinstance(t, k.PCB_VIA) for t in tracks)
        result[name + "_mm"] = round(
            sum(k.ToMM(t.GetLength()) for t in tracks if not isinstance(t, k.PCB_VIA)), 4
        )
    page = drawing(ROOT, 98)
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
