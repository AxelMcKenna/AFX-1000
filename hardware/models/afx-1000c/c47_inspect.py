"""Audit C47 from KiCad 9 and compare every unchanged pad and route to C46-M1."""

import json
import sys
from pathlib import Path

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
    assert any(isinstance(t, k.PCB_TEXT) and "C47    DUAL" in t.GetText() for t in b.GetDrawings())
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

    # Record the new run beside FB_L even though its centre spacing is
    # outside the inherited 1 mm comparison window.
    def vertical(net, x):
        found = []
        for t in b.GetTracks():
            if isinstance(t, k.PCB_VIA) or t.GetNetname() != "/" + net or t.GetLayer() != k.F_Cu:
                continue
            a, c = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
            if a[0] == c[0] == x and abs(a[1] - c[1]) > 5:
                found.append((min(a[1], c[1]), max(a[1], c[1]), k.ToMM(t.GetWidth())))
        assert len(found) == 1
        return found[0]

    a, c, w = vertical("K3_RETURN", 49)
    d, e, z = vertical("FB_L", 50.25)
    report["K3_to_FB_L_edge_gap_mm"] = 1.25 - (w + z) / 2
    report["K3_to_FB_L_parallel_mm"] = round(min(c, e) - max(a, d), 4)
    assert report["K3_to_FB_L_edge_gap_mm"] >= 1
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
        x = 44.5 if i < 2 else 47.5
        y = 35.55 if i % 2 == 0 else 40.5
        assert parts[ref]["value"] == "82 1% 0.75W"
        for pin, px, py, w, h, _ in parts[ref]["pads"]:
            assert (px, py, w, h) == (x, round(y + (-1.4625 if pin == "1" else 1.4625), 4), 1.75, 1.125)
    boards[0] = fresh
    page = (
        prefix.replace("C46-M1", "C47")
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
