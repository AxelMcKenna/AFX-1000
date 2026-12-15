"""Actual-size plan and side projection of the rear jacket routes."""

from html import escape

from c47_rca import HIGH, RADIUS, START, TURN, routes

INK = "#143246"
GREEN = "#00746b"
BLUE = "#2759aa"
AMBER = "#983d0e"
GREY = "#b6c9d0"


def drawing():
    paths, rows = routes()
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
        '<title>C47B rear RCA lead trial</title><rect width="210" height="297" fill="white"/>',
        '<g font-family="DejaVu Sans,sans-serif" stroke-linecap="round" stroke-linejoin="round">',
    ]

    def text(x, y, msg, size=3.3, color=INK, bold=False, anchor="start"):
        svg.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-weight="{700 if bold else 400}" font-size="{size}" text-anchor="{anchor}">{escape(str(msg))}</text>'
        )

    def rect(x, y, w, h, fill, stroke="none"):
        svg.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width=".35"/>'
        )

    def line(points, color, width=0.3, dash="none"):
        coords = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
        svg.append(
            f'<polyline points="{coords}" stroke="{color}" stroke-width="{width}" fill="none" stroke-dasharray="{dash}"/>'
        )

    def dot(x, y, r, color):
        svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    text(11, 14, "AFX-1000C   /   C47B   /   REAR AUDIO", 3.5, GREEN, True)
    text(199, 14, "UNPOWERED TRIAL", 3.5, AMBER, True, "end")
    text(11, 25, "Four shielded leads", 7, INK, True)
    text(11, 33, "View from above   •   Rear wall at top   •   Dimensions in mm   •   Use soft cord", 3.55)
    ox, oy = -203, 48
    rect(11, oy, 120, 2.4, INK)
    rect(222 + ox, oy + 33, 100, 63, "#edf4f7", GREY)
    rect(294.75 + ox, oy + 21, 10, 10, "#ffecd0", "#c5772c")
    text(ox + 299.75, oy + 27, "J2", 3.1, AMBER, True, "middle")
    for x in (226, 318):
        dot(x + ox, oy + 37, 3, GREY)
    text(ox + 270, oy + 91, "trialA   /   front cropped", 3.25, INK, False, "middle")
    for i, row in enumerate(rows):
        net = row["signal"]
        col = GREEN if i < 2 else BLUE
        x = ox + row["jack_x_mm"]
        text(x, 44, net.replace("_", " "), 3.6, col, True, "middle")
        rect(x - 5.1, oy + 2.4, 10.2, 10.4, "#dfe8ec", INK)
        text(x, oy + 8.5, row["jack_x_mm"], 3.2, INK, True, "middle")
        line([(x, oy + 13), (x, oy + 16.6)], col, 0.5, "1 1")
        line([(ox + u, oy + v) for u, v, z in paths[net]], col, 1.7)
        tx = ox + row["pad_x_mm"]
        y = oy + row["tip_y_mm"]
        dot(tx, y, 1.08, AMBER)
        dot(tx, y + 2.54, 1.08, INK)
        text(
            tx + (-2.5 if i >= 2 else 2.5),
            y + 2.25,
            row["board"][2:],
            3.1,
            col,
            True,
            "end" if i >= 2 else "start",
        )
    for y, title, details in [
        (
            49,
            "1    Start on the left",
            ["Follow the row order below.", "Numbers on the jacks are X", "from the tray’s left edge."],
        ),
        (
            76,
            "2    Bend upward",
            [
                f"Rise at Y {TURN - RADIUS:.2f} behind each",
                "key. Lean OUT L to the left",
                "to clear the dry plug J2.",
            ],
        ),
        (
            103,
            "3    Check both ends",
            ["Identify the jack tabs with", "a meter and a loose plug.", "Insulate each separately."],
        ),
    ]:
        text(139, y, title, 3.7, INK, True)
        for i, t in enumerate(details):
            text(139, y + 6 + 4.7 * i, t, 3.12)
    for n, (label, c) in enumerate([("Pin 1    Tip", AMBER), ("Pin 2    Sleeve", INK)]):
        dot(141, 130 + 7 * n, 1.35, c)
        text(145, 131 + 7 * n, label, 3.4, c, True)
    text(11, 155, "OUT R   /   Installed side view", 4.25, INK, True)
    base = 193
    rect(11, base - 2.4, 111, 2.4, INK)
    rect(11, base - 26.9, 111, 2.5, GREY)
    rect(13.4, base - 25.4, 10.4, 13.4, "#dfe8ec", INK)
    rect(44, base - 8, 78, 1.6, GREEN)
    rect(44.2, base - 6.4, 7.6, 4, GREY)
    line([(11 + y, base - z) for x, y, z in paths["OUT_R"]], BLUE, 1.7)
    line([(99.27, base - 14), (99.27, base - 8)], BLUE, 0.6, "1 1")
    text(47, base - 14, f"Z {START:g} at split  /  {HIGH:g} at crest", 3.35, BLUE, True)
    text(130, 163, f"Minimum radius {RADIUS:g}", 3.7, INK, True)
    for i, t in enumerate(
        [
            "Keep the right lead above",
            "the rear screw post while",
            "sliding the jack home.",
            "Check with the lid seated.",
            "Never force it shut.",
        ]
    ):
        text(130, 169 + 4.8 * i, t, 3.35)
    text(11, 204, "Trial lengths   /   Keep the real cable uncut", 4.2, INK, True)
    rect(11, 209, 188, 9, INK)
    for x, t in [(14, "Jack"), (52, "Insert"), (100, "Jacket path"), (157, "Trial cord")]:
        text(x, 215, t, 3.5, "white", True)
    for i, r in enumerate(rows):
        y = 224 + 8 * i
        if i % 2:
            rect(11, y - 5.5, 188, 8, "#edf4f7")
        for x, t in [
            (14, r["signal"].replace("_", " ")),
            (52, r["board"]),
            (100, f"{r['jacket_arc_and_straight_mm']:.1f}"),
            (157, r["trial_cord_mm"]),
        ]:
            text(x, y, t, 3.55, INK, True)
    text(
        11,
        259,
        "Jacket path runs between the two splits. Cord includes at least 40 mm extra for handling.",
        3.35,
    )
    text(
        11,
        266,
        "Print at actual size. Check the ruler. Cable shape, bare ends and restraint need a real fit test.",
        3.35,
    )
    line([(11, 279), (111, 279)], INK, 0.4)
    for i in range(11):
        line([(11 + 10 * i, 279), (11 + 10 * i, 275 if i % 5 == 0 else 277)], INK, 0.4)
    text(117, 280, "100 mm", 3.5, INK, True)
    text(199, 280, "ENGINEERING HOLD", 3.25, AMBER, True, "end")
    return "\n".join(svg + ["</g></svg>"]) + "\n"
