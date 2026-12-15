"""Verify new entry sense track and placement against the C45 three-board set."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c11.inspect_pcb import audit
from c19_assembly import board
from c19_inspect import parallels
from c38_inspect import relay_land_patterns
from c44_inspect import verify_returns
from c46_design import AUDIO, BASE, CHANGES, DROP, ROOT


def check(out, save):
    b = k.LoadBoard(str(AUDIO / "insert.kicad_pcb"))
    report = audit(AUDIO / "insert", (0, 0), 2, out)
    relay_land_patterns(b, te=True, fixed=True)
    verify_returns(b, report)
    report["near_parallel_mm"] = parallels(b)
    assert any(isinstance(t, k.PCB_TEXT) and "C46-M1    DUAL" in t.GetText() for t in b.GetDrawings())
    prefix, body = (BASE / "c45/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    fresh = board("c46/audio/insert", 100, 100)
    old = boards[0]["parts"]
    parts = fresh["parts"]
    assert parts.keys() == (old.keys() - DROP) | {"R542"}
    old["U32"]["pads"][4][-1] = "ENTRY_SENSE"
    for ref in parts.keys() - CHANGES.keys():
        for key in ("value", "pads", "face"):
            assert parts[ref][key] == old[ref][key], (ref, key)
    for ref in ("R501", "R500"):
        assert [p[:-1] for p in parts[ref]["pads"]] == [p[:-1] for p in old[ref]["pads"]]
    monitored = [t for t in b.GetTracks() if t.GetNetname() == "/ENTRY_SENSE"]
    report["sense_trace_mm"] = round(
        sum(k.ToMM(t.GetLength()) for t in monitored if not isinstance(t, k.PCB_VIA)), 3
    )
    report["sense_vias"] = sum(isinstance(t, k.PCB_VIA) for t in monitored)
    assert report["sense_vias"] == 6
    boards[0] = fresh
    page = (
        prefix.replace("C44", "C46")
        .replace("C46 + C45", "C46-M1 + C45")
        .replace("C46 audio insert", "C46-M1 audio insert")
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
