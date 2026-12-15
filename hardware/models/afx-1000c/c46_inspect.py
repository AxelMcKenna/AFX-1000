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
    power = board("c46/power/power", 94, 58)["parts"]
    prior = boards[1]["parts"]
    assert power.keys() == prior.keys()
    offsets = {"J24": (1, 4), "C7": (1.25, 1)}
    for ref, part in power.items():
        old = prior[ref]
        assert part["value"] == old["value"] and part["face"] == old["face"]
        dx, dy = offsets.get(ref, (0, 0))
        for p, q in zip(old["pads"], part["pads"], strict=True):
            assert [p[0], p[1] + dx, p[2] + dy, *p[3:]] == q, (ref, p, q)
        old["pads"] = part["pads"]
    prior["C7"]["note"] = "Positive pad 1. Height <=12 mm. Check 1.5 mm clearance to module."
    prior["C8"]["note"] = "Positive pad 1. Height <=16 mm. Check 1.4 mm clearance to plug and leads."
    prior["J24"]["note"] = "C45B S2. Pin 1 nearest the front. Leave cavity 2 empty."
    page = (
        prefix.replace("C44", "C46")
        .replace("C46 + C45", "C46-M1 + C45B")
        .replace("C45 S2 power", "C45B S2 power")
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
