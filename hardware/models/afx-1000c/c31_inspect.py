"""Use KiCad to compare all tracks and pads with C19 and refresh the locator."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c16_inspect import compare
from c19_assembly import board
from c19_inspect import parallels
from c31_build import AUDIO, MASTER, NEW, OLD, PREV, ROOT


def locator():
    s = (PREV / "assembly.html").read_text()
    prefix, body = s.split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    a = board("c31/audio/insert", 100, 100)
    u = boards[0]["parts"]["U35"]
    assert u["value"] == OLD
    for ref in ("U35", "C33", "R29", "R30", "R31"):
        boards[0]["parts"][ref] = a["parts"][ref]
    assert a["parts"]["U35"]["value"] == NEW
    assert boards[0] == a
    prefix = (
        prefix.replace("C29 assembly map", "C31 assembly map")
        .replace("C29 &nbsp; ·", "C31 &nbsp; ·")
        .replace("C19 audio insert", "C31 audio insert")
    )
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
            {"/+3V3", "/GND", "/RELAY_PERMISSION", "/CONTACTS_DRIVE", "/PERMISSION_N"},
            {"U35", "C33"},
            set(),
            layers=2,
        )
        close = parallels(k.LoadBoard(str(AUDIO / "insert.kicad_pcb")))
        assert close == parallels(k.LoadBoard(str(MASTER / "insert.kicad_pcb")))
        result["close_parallel_mm"] = close
        print(json.dumps(result))
