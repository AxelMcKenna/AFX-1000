"""Audit C41 reference nets against the C39 layout and update the combined map."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c16_inspect import compare
from c19_assembly import board
from c19_inspect import parallels
from c38_inspect import relay_land_patterns
from c41_design import AUDIO, BASE, ROOT


def check(out, save):
    old = BASE / "c39/audio"
    report = compare(
        out, AUDIO, old, {"/BIAS_IN", "/VREF_2V5"}, {"R542"}, {("U28", "3"), ("U28", "5")}, layers=2
    )
    b = k.LoadBoard(str(AUDIO / "insert.kicad_pcb"))
    relay_land_patterns(b, te=True)
    prior = k.LoadBoard(str(old / "insert.kicad_pcb"))
    assert parallels(b) == parallels(prior)
    report["near_parallel_mm"] = parallels(b)
    assert any(isinstance(t, k.PCB_TEXT) and "C41    DUAL" in t.GetText() for t in b.GetDrawings())
    prefix, body = (BASE / "c40/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    a = board("c41/audio/insert", 100, 100)
    for ref in ("K1", "U28", "R542"):
        boards[0]["parts"][ref] = a["parts"][ref]
    assert boards[0] == a
    pads = a["parts"]["R542"]["pads"]
    assert [(p[0], p[1], p[2], p[-1]) for p in pads] == [
        ("1", 29.15, 33.1, "VREF_2V5"),
        ("2", 27.5, 33.1, "BIAS_IN"),
    ], pads
    page = (
        prefix.replace("C39", "C41")
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )
    if save:
        (ROOT / "assembly.html").write_text(page)
    assert (ROOT / "assembly.html").read_text() == page
    return report


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]), "--save" in sys.argv)))
