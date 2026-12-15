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


def relay_land_patterns(b, *, te=False, passive=False, fixed=False):
    # Omron K046-E1 p4 is a bottom view. K106-E1 p6 is a top view.
    # Compare each pin independently of the shared C37 footprints and symbols.
    for ref, part, x, nets in (
        ("K1", "G5V-2-H1 DC5", 80, "+5V OUT_L IN_L WET_L WET_R IN_R OUT_R COIL_LOW"),
        ("K2", "G6K-2F-Y DC5", 24.5, "+5V IP_L PAD_L - - PAD_R IP_R GAIN_LOW"),
        ("K3", "G6K-2F-Y DC5", 51.5, "+5V - FB_L OP_L OP_R FB_R - GAIN_LOW"),
    ):
        if fixed and ref == "K2":
            assert te and not b.FindFootprintByReference("K2")
            continue
        if te and ref != "K1":
            # TE IM relay Rev 0117 pp. 2–3, SMT gull wings, top view.
            part, x = "IM21GR", x + 0.5
            nets = nets.replace("GAIN_LOW", ref + "_RETURN")
        if passive and ref == "K2":
            assert te
            nets = "+5V NC_L ADC_L HI_L HI_R ADC_R NC_R K2_RETURN"
        fp = b.FindFootprintByReference(ref)
        assert fp.GetValue() == part and fp.GetLayer() == k.F_Cu and len(list(fp.Pads())) == 8
        tht = ref == "K1"
        pins = (1, 4, 6, 8, 9, 11, 13, 16) if tht else range(1, 9)
        ys = (32, 39.62, 44.7, 49.78) if tht else (38.2, 41.4, 43.6, 45.8)
        size = (1.5, 1.5) if tht else (1.8, 0.8)
        if te and not tht:
            size = (2, 0.7)
        drill = (1, 1) if tht else (0, 0)
        for i, (pin, net) in enumerate(zip(pins, nets.split(), strict=True)):
            pad = fp.FindPadByNumber(str(pin))
            px = x if i < 4 else x + (7.62 if tht else (6 if te else 7))
            assert k.ToMM(pad.GetPosition()) == (px, ys[min(i, 7 - i)])
            assert k.ToMM(pad.GetSize()) == size and k.ToMM(pad.GetDrillSize()) == drill
            assert pad.IsOnLayer(k.F_Mask) and pad.IsOnLayer(k.F_Paste) != tht
            if net == "-":
                throw = "NO" if ref == "K2" else "NC"
                net = f"unconnected-({ref}-{throw}{1 if i < 4 else 2}-Pad{pin})"
            assert pad.GetNetname().removeprefix("/") == net, (ref, pin)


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
    relay_land_patterns(b)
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
