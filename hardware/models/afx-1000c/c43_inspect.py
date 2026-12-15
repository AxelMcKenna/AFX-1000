"""Check native footprints and generate the combined map for the C43 candidate."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c11.inspect_pcb import audit
from c19_assembly import board
from c19_inspect import parallels
from c38_inspect import relay_land_patterns
from c43_design import AUDIO, BASE, DROP, LADDER, ROOT


def check(out, save):
    b = k.LoadBoard(str(AUDIO / "insert.kicad_pcb"))
    report = audit(AUDIO / "insert", (0, 0), 2, out)
    relay_land_patterns(b, te=True, passive=True)
    report["near_parallel_mm"] = parallels(b)
    assert any(isinstance(t, k.PCB_TEXT) and "C43    DUAL" in t.GetText() for t in b.GetDrawings())
    prefix, body = (BASE / "c42/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    a = board("c43/audio/insert", 100, 100)
    parts = a["parts"]
    old = boards[0]["parts"]
    assert set(parts) == old.keys() - DROP
    changed = {f"R{start + i}" for start in (410, 430) for i in LADDER} | {"K2"}
    for ref in parts.keys() - changed:
        for key in ["value", "face", "pads"]:
            assert parts[ref][key] == old[ref][key], (ref, key)
    boards[0] = a
    page = (
        prefix.replace("C42", "C43")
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
