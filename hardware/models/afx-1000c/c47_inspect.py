"""Audit C47B from KiCad 9 and compare every unchanged pad and route to C46-M1."""

import json
import sys
from pathlib import Path

import c47_spacing
import pcbnew as k
from c16_inspect import compare
from c19_assembly import board
from c19_inspect import parallels
from c38_inspect import relay_land_patterns
from c44_inspect import verify_returns
from c47_design import AUDIO, BASE, REFS, ROOT, old


def check(out, save):
    b = k.LoadBoard(str(AUDIO / "insert.kicad_pcb"))
    changed = {"/GAIN_LOW", "/K3_RETURN", "/BALLAST_A", "/BALLAST_B"}
    report = compare(out, AUDIO, old.AUDIO, changed, set(REFS), set(), layers=2)
    relay_land_patterns(b, te=True, fixed=True)
    verify_returns(b, report)
    assert any(isinstance(t, k.PCB_TEXT) and "C47B    DUAL" in t.GetText() for t in b.GetDrawings())
    previous = k.LoadBoard(str(old.AUDIO / "insert.kicad_pcb"))

    def vias(pcb):
        return sorted(
            (t.GetNetname(), k.ToMM(t.GetPosition()), t.GetDrillValue(), t.GetWidth(k.F_Cu))
            for t in pcb.GetTracks()
            if isinstance(t, k.PCB_VIA)
        )

    assert vias(previous) == vias(b)
    report["unchanged_vias"] = len(vias(b))
    report["near_parallel_mm"] = parallels(b)
    report["prior_parallel_mm"] = parallels(previous)
    assert report["near_parallel_mm"] == report["prior_parallel_mm"]

    report["bank_spacing"] = c47_spacing.check(b, save)
    prefix, tail = (BASE / "c46/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(tail)
    fresh = board("c47/audio/insert", 100, 100)
    prior = boards[0]["parts"]
    parts = fresh["parts"]
    assert parts.keys() == prior.keys() | set(REFS)
    for ref in parts.keys() - set(REFS):
        for key in ("value", "pads", "face"):
            assert prior[ref][key] == parts[ref][key], (ref, key)
    for i, ref in enumerate(REFS):
        x = 47.7 if i < 2 else 45.0
        y = 40.85 if i % 2 == 0 else 36.05
        assert parts[ref]["value"] == "82 1% 0.75W"
        for pin, px, py, w, h, _ in parts[ref]["pads"]:
            assert (px, py, w, h) == (x, round(y + (1.4625 if pin == "1" else -1.4625), 4), 1.75, 1.125)
    boards[0] = fresh
    page = (
        prefix.replace("C46-M1", "C47B")
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + tail[n:]
    )
    if save:
        (ROOT / "assembly.html").write_text(page)
    assert (ROOT / "assembly.html").read_text() == page
    return report


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]), "--save" in sys.argv)))
