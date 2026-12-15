"""A4 visual inspection guide using the pad centres of the actual C51 PCB."""

from c47_plug_card import AMBER, GREEN, INK, PALE, sheet


def draw(pads):
    s, text, line, rect, _ = sheet("AFX-1000C • C51 supervisor check")
    text(11, 14, "AFX-1000C    /    W BOARD    •    C51 POWER S2", 3.45, GREEN, True)
    text(199, 14, "ENGINEERING HOLD", 3.45, AMBER, True, "end")
    text(11, 25, "Two supervisors, opposite orientations", 6.45, INK, True)
    text(11, 33, "Component side    /    Power switch at top    /    Pad centres from the routed board")
    rect(11, 39, 188, 35, PALE)
    rect(16, 42, 47, 29, INK)
    for ref, pin, x, y, w, h, net in pads:
        rect(16 + (x - w / 2) * 0.5, 42 + (y - h / 2) * 0.5, w * 0.5, h * 0.5, "#7b9eab")
    line([(22, 57), (33, 57), (33, 62), (22, 62), (22, 57)], "#ffcc66", 0.55)
    text(70, 48, "Start with the C51 POWER S2 board marking.", 3.8, INK, True)
    text(70, 55, "The earlier three-pin U14 footprint is incompatible.")
    text(70, 61, "Check the supplier label, chip marking and pin 1.")
    text(70, 67, "Keep the two SOT-23-6 tapes in separate trays.")
    text(11, 83, "Detail    /    U7 and U14", 4.6, INK, True)
    text(199, 83, "Yellow marks IC pin 1", 3.45, GREEN, True, "end")
    rect(11, 88, 188, 73, INK)

    def pos(x, y):
        return 11 + (x - 12) * 8.5, 88 + (y - 30.9) * 8.5

    for ref, pin, x, y, w, h, net in pads:
        if not (12.6 < x < 33.7 and 31.5 < y < 38.9):
            continue
        target = ref in ("U7", "U14")
        shade = (
            "#ffda76"
            if target and pin == "1"
            else "#a2eee1"
            if target
            else "#a8c9d5"
            if ref in ("R34", "R35", "C34", "C9")
            else "#405c6c"
        )
        px, py = pos(x, y)
        rect(px - w * 4.25, py - h * 4.25, w * 8.5, h * 8.5, shade)
        if target:
            text(px, py + 1, pin, 3, INK, True, "middle")
    for x, y, ref in [
        (16, 35.5, "U7"),
        (24.65, 33.8, "U14"),
        (21.77, 34.7, "R35"),
        (24.65, 36.55, "R34"),
        (27.85, 34.3, "C34"),
        (30.8, 35.5, "C9"),
    ]:
        px, py = pos(x, y)
        text(px, py + 1, ref, 3.1, "white", True, "middle")
    for x, y, mark in [(16, 33.55, "AVW  •  G01"), (24.65, 31.95, "AVR  •  G18")]:
        px, py = pos(x, y)
        text(px, py, mark, 3.6, "#ffda76", True, "middle")
    text(
        11,
        169,
        "Top view of lands only. Neighbouring pads appear in grey. Verify tape rotation separately.",
        3.2,
    )
    rect(11, 177, 188, 9, GREEN)
    columns = [14, 42, 90, 135]
    for x, title in zip(columns, ["Location", "Fit", "Function", "Check"], strict=True):
        text(x, 183, title, 3.4, "white", True)
    for i, row in enumerate(
        [
            ("U7", "TPS3808G01", "STAR5 monitor", "AVW • pin 1 lower right"),
            ("U14", "TPS3808G18", "ON monitor", "AVR • pin 1 upper left"),
            ("R34", "100 kΩ", "Delay selection", "U14.4 to PROTECTED"),
            ("R35", "68.1 kΩ", "Reset pull-up", "U14.1 to PROTECTED"),
            ("C34", "100 nF", "Local bypass", "U14.6 to ground"),
            ("C9", "100 nF", "U3 bypass", "Moved next to C34"),
        ]
    ):
        y = 186 + i * 9
        if i % 2 == 0:
            rect(11, y, 188, 9, PALE)
        for x, label in zip(columns, row, strict=True):
            text(x, y + 6, label, 3.3, INK, x == 14)
    text(11, 251, "Unpowered inspection", 4.5, GREEN, True)
    for i, caption in enumerate(
        [
            "U14 pins 3 and 6 share PROTECTED. Pin 2 goes to ground.",
            "Pin 5 joins C1 pad 1 on ON. R36 separates this node from U1 pin 1.",
            "Pin 1 joins U13 pin 3. Check all six joints under magnification.",
            "An empty R34 position selects a much shorter delay. Reject missing parts.",
        ]
    ):
        rect(11, 257 + 7.5 * i, 3.3, 3.3, "white", INK)
        text(18, 260 + 7.5 * i, caption, 3.4)
    text(
        11,
        291,
        "C51    /    Assembly review only    •    No release for fabrication or power",
        3.2,
        AMBER,
        True,
    )
    return ("\n".join(s) + "</g></svg>\n").encode()
