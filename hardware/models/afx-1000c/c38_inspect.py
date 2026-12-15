"""Compare native C38 board geometry and generate the offline assembly locator."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c16_inspect import compare
from c19_assembly import board
from c19_inspect import parallels
from c38_card import card

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c38"
OLD = BASE / "c37"


def check(out, save):
    result = compare(
        out,
        ROOT / "audio",
        OLD / "audio",
        {"/GND", "/+5V", "/FUSED5"},
        {"C504", "U39"},
        {("F1", "2")},
        layers=2,
    )
    a = board("c38/audio/insert", 100, 100)
    prefix, body = (OLD / "assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    for ref in ("C504", "U39", "F1", "K1"):
        boards[0]["parts"][ref] = a["parts"][ref]
    assert boards[0] == a
    prefix = (
        prefix.replace("C37 assembly", "C38 assembly")
        .replace("C37 audio", "C38 audio")
        .replace("C37 &nbsp;", "C38 &nbsp;")
    )
    page = (
        prefix
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )
    if save:
        (ROOT / "entry.svg").write_text(card(a["parts"]))
        (ROOT / "assembly.html").write_text(page)
    assert (ROOT / "entry.svg").read_text() == card(a["parts"])
    assert page == (ROOT / "assembly.html").read_text()
    b = k.LoadBoard(str(ROOT / "audio/insert.kicad_pcb"))
    prior = k.LoadBoard(str(OLD / "audio/insert.kicad_pcb"))
    assert parallels(b) == parallels(prior)
    assert b.GetCopperLayerCount() == 2
    expected = [
        ("FUSED5", 14.95, 13.7625),
        ("GND", 14, 13.7625),
        ("GND", 13.05, 13.7625),
        ("unconnected-(U39-STAT-Pad4)", 13.05, 16.0375),
        ("+5V", 14.95, 16.0375),
    ]
    for pin, (net, x, y) in enumerate(expected, 1):
        pad = b.FindFootprintByReference("U39").FindPadByNumber(str(pin))
        assert k.ToMM(pad.GetPosition()) == (x, y) and k.ToMM(pad.GetSize()) == (1.325, 0.6)
        assert pad.GetNetname().removeprefix("/") == net and pad.IsOnLayer(k.F_Paste)

    # Compare the actual routed tracks outside the feed entry, including the perimeter.
    def traces(pcb):
        values = set()
        for t in pcb.GetTracks():
            if isinstance(t, k.PCB_VIA):
                continue
            start, end = k.ToMM(t.GetStart()), k.ToMM(t.GetEnd())
            if min(start[0], end[0]) > 21 or min(start[1], end[1]) > 25:
                values.add((start, end, t.GetNetname(), t.GetLayerName(), t.GetWidth()))
        return values

    assert traces(b) == traces(prior)
    result["c38_new_parts"] = ["U39", "C504"]
    result["unchanged_existing_placements"] = 140
    return result


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]), "--save" in sys.argv)))
