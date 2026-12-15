"""Compare the C19 artwork and unchanged C17 pins in KiCad 9."""

import json
import sys
from collections import defaultdict
from math import hypot
from pathlib import Path

import pcbnew as k
from c16_inspect import compare

ROOT = Path(__file__).resolve().parent
AUDIO = ROOT / "c19/audio"


def parallels(board):
    """Sum projected close parallel trace lengths by pair and relative side."""
    quiet = set(
        "REF_SENSE CT_LINE VMID VREF_2V5 BIAS_IN SHUNT SHUNT_FB BIAS_FIRST BIAS_FILTERED LINE_BIAS MID_SENSE OV_SENSE".split()
    )
    switching = set(
        (
            "DSP_HEALTHY DSP_READY HEARTBEAT HEARTBEAT_SEEN GAIN_LOW BALLAST_A BALLAST_B K2_RETURN K3_RETURN CLEAR_N GATE COIL_LOW "
            "RELAY_PERMISSION RELAY_GATE MANUAL_N CONTACTS_DRIVE SEND PERMISSION_N MID_OK CRST WD_OK "
            "RAILS_OK EXT_RAILS_OK PG_OK D28 D28_DRIVE"
        ).split()
    )
    audio, control = [], []
    for trace in board.GetTracks():
        if isinstance(trace, k.PCB_VIA):
            continue
        net = trace.GetNetname().removeprefix("/")
        if net.endswith(("_L", "_R")) or net in quiet:
            group = audio
        elif net in switching:
            group = control
        else:
            continue
        x, y = k.ToMM(trace.GetStart())
        u, v = k.ToMM(trace.GetEnd())
        length = hypot(u - x, v - y)
        group.append((net, trace.GetLayer(), (u - x) / length, (v - y) / length, x, y, u, v, length))
    runs = defaultdict(float)
    for net, layer, dx, dy, x, y, _, _, length in audio:
        for signal, face, vx, vy, p, q, u, v, _ in control:
            if abs(vx * dy - vy * dx) > 1e-6 or abs(dx * (q - y) - dy * (p - x)) > 1.0:
                continue
            start, end = sorted([dx * (p - x) + dy * (q - y), dx * (u - x) + dy * (v - y)])
            overlap = min(end, length) - max(start, 0)
            if overlap > 1e-6:
                runs[net + " " + signal + (" same" if layer == face else " opposite")] += overlap
    return {pair: round(amount, 3) for pair, amount in sorted(runs.items())}


def inspect(out):
    changed = {
        "/GND",
        "/+3V3",
        "/+5V",
        "/A24",
        "/CLEAR_N",
        "/DSP_HEALTHY",
        "/DSP_READY",
        "/EXT_RAILS_OK",
        "/GAIN_LOW",
        "/SEND",
        "/HEARTBEAT",
        "/HEARTBEAT_SEEN",
        "/IN_R",
        "/IP_L",
        "/MANUAL_N",
        "/PG_OK",
        "/RAILS_OK",
        "/RELAY_GATE",
        "/RELAY_PERMISSION",
        "/SHUNT",
        "/WD_OK",
        "/WET_R",
    }
    result = compare(out, AUDIO, ROOT / "c17/audio", changed, set(), set(), layers=2)
    b = k.LoadBoard(str(AUDIO / "insert.kicad_pcb"))
    (zone,) = b.Zones()
    assert zone.GetNetname() == "/GND"
    assert set(zone.GetLayerSet().Seq()) == {k.F_Cu, k.B_Cu}
    bounds = b.GetBoardEdgesBoundingBox()
    assert k.ToMM(bounds.GetSize()) == (100.05, 100.05)
    result["ground_area_mm2"] = {}
    for layer in (k.F_Cu, k.B_Cu):
        fill = zone.GetFilledPolysList(layer)
        if layer == k.B_Cu:
            assert fill.OutlineCount() == 1
        result["ground_area_mm2"][b.GetLayerName(layer)] = round(fill.Area() / 1e12, 1)
    result["close_parallel_mm"] = parallels(b)
    return result


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1]))))
