"""Check native footprints and generate the combined map for the C44 candidate."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c11.inspect_pcb import audit
from c19_assembly import board
from c19_inspect import parallels
from c38_inspect import relay_land_patterns
from c44_design import AUDIO, BANKS, BASE, DROP, ROOT


def check(out, save):
    b = k.LoadBoard(str(AUDIO / "insert.kicad_pcb"))
    report = audit(AUDIO / "insert", (0, 0), 2, out)
    relay_land_patterns(b, te=True, fixed=True)
    report["near_parallel_mm"] = parallels(b)
    assert any(isinstance(t, k.PCB_TEXT) and "C44    DUAL" in t.GetText() for t in b.GetDrawings())
    prefix, body = (BASE / "c43/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    a = board("c44/audio/insert", 100, 100)
    parts = a["parts"]
    old = boards[0]["parts"]
    new = {f"R{x + i}" for x in BANKS.values() for i in range(10)}
    assert set(parts) == (old.keys() - DROP) | new
    verify_returns(b, report)
    for ref in parts.keys() - new:
        for key in ["value", "face", "pads"]:
            assert parts[ref][key] == old[ref][key], (ref, key)
    boards[0] = a
    page = (
        prefix.replace("C43", "C44")
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )
    if save:
        (ROOT / "assembly.html").write_text(page)
    assert (ROOT / "assembly.html").read_text() == page
    return report


def verify_returns(b, report):
    vias = {
        k.ToMM(t.GetPosition())
        for t in b.GetTracks()
        if isinstance(t, k.PCB_VIA) and t.GetNetname() == "/GND"
    }
    returns = set()
    for ch, first in BANKS.items():
        x = 23.25 if ch == "L" else 33.75
        for i in range(5):
            point = (x, 18 - 2 * i)
            assert point in vias
            pad = b.FindFootprintByReference(f"R{first + 5 + i}").FindPadByNumber("2")
            assert pad.GetNetname() == "/GND"
            ends = {k.ToMM(pad.GetPosition()), point}
            assert any(
                t.GetNetname() == "/GND"
                and t.GetLayer() == k.F_Cu
                and {k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())} == ends
                for t in b.GetTracks()
            )
            returns.add(point)
    assert len(returns) == 10
    report["dedicated_ground_vias"] = len(returns)


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]), "--save" in sys.argv)))
