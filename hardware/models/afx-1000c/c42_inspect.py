"""Check unchanged C39 pads and routing, C42 values and probe locations."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c16_inspect import compare
from c19_assembly import board
from c19_inspect import parallels
from c38_inspect import relay_land_patterns
from c42_design import AUDIO, BASE, CHANGES, ROOT, contract


def check(out, save):
    old = BASE / "c39/audio"
    report = compare(out, AUDIO, old, set(), set(), set(), layers=2)
    b = k.LoadBoard(str(AUDIO / "insert.kicad_pcb"))
    relay_land_patterns(b, te=True)
    prior = k.LoadBoard(str(old / "insert.kicad_pcb"))
    assert parallels(b) == parallels(prior)
    report["near_parallel_mm"] = parallels(b)
    assert any(isinstance(t, k.PCB_TEXT) and "C42    DUAL" in t.GetText() for t in b.GetDrawings())
    prefix, body = (BASE / "c40/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    a = board("c42/audio/insert", 100, 100)
    for ref in CHANGES | {"K1"}:
        assert boards[0]["parts"][ref]["pads"] == a["parts"][ref]["pads"]
        boards[0]["parts"][ref] = a["parts"][ref]
    assert boards[0] == a
    assert "R542" not in a["parts"]
    assert [p[-1] for p in a["parts"]["U28"]["pads"]] == [
        "BUF_L",
        "PAD_L",
        "VREF_2V5",
        "GND",
        "VREF_2V5",
        "PAD_R",
        "BUF_R",
        "+5V",
    ]
    page = (
        prefix.replace("C39", "C42")
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )
    if save:
        (ROOT / "assembly.html").write_text(page)
    assert (ROOT / "assembly.html").read_text() == page
    return report


def build():
    b = k.LoadBoard(str(BASE / "c39/audio/insert.kicad_pcb"))
    for t in b.GetDrawings():
        if isinstance(t, k.PCB_TEXT):
            t.SetText(t.GetText().replace("C39    DUAL", "C42    DUAL"))
    for p in contract():
        if p["ref"] in CHANGES:
            b.FindFootprintByReference(p["ref"]).SetValue(p["part"])
    k.SaveBoard(str(AUDIO / "insert.kicad_pcb"), b)


if __name__ == "__main__":
    if sys.argv[1] == "--build":
        build()
    else:
        print(json.dumps(check(Path(sys.argv[1]), "--save" in sys.argv)))
