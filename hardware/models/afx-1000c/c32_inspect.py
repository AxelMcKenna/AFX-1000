"""Use KiCad to compare all tracks and pads with C31 and refresh the locator."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c16_inspect import compare
from c19_assembly import board
from c19_inspect import parallels
from c32_build import AUDIO, BEFORE, MASTER, ROOT, VALUES


def locator():
    s = (BEFORE / "assembly.html").read_text()
    prefix, body = s.split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    a = board("c32/audio/insert", 100, 100)
    for ref in (*VALUES, "C34", "C35"):
        boards[0]["parts"][ref] = a["parts"][ref]
    assert boards[0] == a
    prefix = prefix.replace("C31", "C32")
    return (
        prefix
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )


if __name__ == "__main__":
    target = ROOT / "assembly.html"
    html = locator()
    if sys.argv[1] == "--save":
        target.write_text(html)
    else:
        assert html == target.read_text()
        result = compare(
            Path(sys.argv[1]),
            AUDIO,
            MASTER,
            {"/GND", "/RELAY_GATE", "/GATE"},
            {"C34", "C35"},
            set(),
            layers=2,
        )
        close = parallels(k.LoadBoard(str(AUDIO / "insert.kicad_pcb")))
        assert close == parallels(k.LoadBoard(str(MASTER / "insert.kicad_pcb")))
        result["close_parallel_mm"] = close
        print(json.dumps(result))
