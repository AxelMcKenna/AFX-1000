"""Locate the monitored nodes from C47B pads in the matched C48B assembly map."""

import json
from pathlib import Path

from c47_plug_card import AMBER, BLUE, GREEN, INK, PALE, sheet

ROOT = Path(__file__).resolve().parent / "c48"


def drawing():
    data = (ROOT / "assembly.html").read_text().split("const boards=")[1]
    board = json.JSONDecoder().raw_decode(data)[0][0]
    assert (board["w"], board["h"]) == (100, 100)
    parts = board["parts"]
    views = {
        "U32": ("Entry", 15, 62, "1 2 5 6", "EXT_RAILS_OK GND ENTRY_SENSE +3V3"),
        "U26": ("Local", 45, 62, "1 2 5 6", "PG_OK GND SENSE5 +3V3"),
        "Q1": ("Gate", 82, 14, "1 2 3", "RELAY_GATE GND COIL_LOW"),
        "K1": (
            "Contacts",
            83.81,
            40.89,
            "1 16 4 13 6 11 8 9",
            "+5V COIL_LOW OUT_L OUT_R IN_L IN_R WET_L WET_R",
        ),
    }
    s, text, line, rect, _ = sheet("AFX-1000C C48B • Insert loss probe locations")
    text(11, 14, "AFX–1000C    /    C48B     •     C47B STEREO INSERT", 3.45, BLUE, True)
    text(199, 14, "ENGINEERING HOLD", 3.4, AMBER, True, "end")
    text(11, 26, "Dry bypass after insert power loss", 6.8, INK, True)
    text(11, 34, "Component side throughout. Locate pads with power removed. No live hand probing.", 3.45)
    rect(11, 42, 100, 100, INK)
    for name, item in parts.items():
        for _, x, y, w, h, _ in item["pads"]:
            rect(11 + x - w / 2, 42 + y - h / 2, w, h, "#628391" if name not in views else "white")
    for name, (title, x, y, pins, nets) in views.items():
        part = parts[name]
        assert part["face"] == "F.Cu"
        ref = {n: net for n, *_, net in part["pads"]}
        assert [ref[n] for n in pins.split()] == nets.split()
        ix = 11 + x
        iy = 42 + y
        box = 6.5 if name != "K1" else 13.5
        ht = 5.5 if name != "K1" else 22
        rect(ix - box / 2, iy - ht / 2, box, ht, "none", "#ffcb65")
        rect(ix - 5.5, iy - ht / 2 - 6.4, 11, 6, "#ffcb65")
        text(ix, iy - ht / 2 - 2, name, 3.0, INK, True, "middle")
    text(119, 47, "A    /    C47B", 4.2, GREEN, True)
    text(119, 54, "X right, Y down from upper left.", 3.4)
    text(119, 60, "Pad centres in mm. Verify nets.", 3.4)
    for i, (key, label) in enumerate(
        [("U32.5", "Entry sense"), ("U26.5", "Local sense"), ("U26.1", "PG_OK"), ("Q1.1", "Q1 gate")]
    ):
        name, n = key.split(".")
        (pad,) = [p for p in parts[name]["pads"] if p[0] == n]
        y = 70 + 13 * i
        text(119, y, key, 3.4, BLUE, True)
        text(139, y, label, 3.4, INK, True)
        text(119, y + 5.2, f"X {pad[1]:.4f}    Y {pad[2]:.4f}", 3.35)
    text(119, 123, "K1    /    Left and right", 3.7, GREEN, True)
    text(119, 130, "Dry     4–6     and     13–11", 3.5)
    text(119, 137, "Wet    4–8     and     13–9", 3.5)
    for i, (name, (title, x, y, *_)) in enumerate(views.items()):
        cx = 33.5 + 47.5 * i
        text(cx, 154, name + "   /   " + title, 3.45, BLUE, True, "middle")
        rect(cx - 22.5, 158, 45, 39, PALE)
        scale = 1.82 if name == "K1" else 10
        for n, px, py, w, h, net in parts[name]["pads"]:
            a, b = cx + scale * (px - x), 177.5 + scale * (py - y)
            color = GREEN if net in ("RELAY_GATE", "ENTRY_SENSE", "SENSE5", "PG_OK") else INK
            if name == "K1":
                rect(a - 3.1, b - 2.9, 6.2, 5.8, color)
            else:
                rect(a - w * scale / 2, b - h * scale / 2, w * scale, h * scale, color)
            text(a, b + 1.1, n, 3.2, "white", True, "middle")
    text(11, 205, "Enlarged pads. Reference U32 and U26 to their own pin 2. Check +3.3 V on pin 6.", 3.45)
    text(
        11,
        212,
        "Measure Q1 pin 1 relative to pin 2. K1 pin numbers show the top view, through the case.",
        3.45,
    )
    rect(11, 220, 188, 47, PALE)
    text(16, 229, "Two captures on a separately cleared fixture", 4, GREEN, True)
    text(16, 237, "Record source removal, both sense nodes and the logic supply in each capture.", 3.45)
    text(16, 244, "First record PG_OK, gate and both poles. Then remove contact instrumentation", 3.45)
    text(16, 251, "and record both outputs with silent inputs. Preserve the DC reference. Include", 3.45)
    text(16, 258, "at least 1 ms before removal and 15 ms after the first trip, plus uncertainty.", 3.45)
    text(
        11,
        276,
        "Limits including uncertainty    /    5 ms to dry    •    Gate ≤0.40 V    •    Silent peak ≤5 mV",
        3.55,
        INK,
        True,
    )
    text(11, 285, "See c48/LOSS.md for full conditions. Keep both USB leads disconnected during setup.", 3.35)
    return "\n".join(s + ["</g></svg>"]) + "\n"
