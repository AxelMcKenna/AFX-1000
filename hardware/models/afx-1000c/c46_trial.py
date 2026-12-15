"""Orientation and hole map for the four disposable trial plates."""

from c42_sheets import BLUE, GREEN, INK, ORANGE
from verify_c42_fit import locations


def diagram(holes, obstacles, split):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1392" height="1512" viewBox="0 0 348 378">',
        '<rect width="348" height="378" fill="white"/>',
        '<g font-family="DejaVu Sans" fill="#112738">',
    ]

    def text(x, y, t, size=4, c=INK, bold=True, anchor="start"):
        weight = 700 if bold else 400
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{c}">{t}</text>'
        )

    def rect(x, y, w, h, c, fill):
        svg.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke="{c}" stroke-width=".4" fill="{fill}"/>'
        )

    def dot(x, y, r, c, fill):
        svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{c}" stroke-width=".32" fill="{fill}"/>')

    rect(0, 0, 348, 27, INK, INK)
    text(11, 11, "C46-M1 + C45B    /    Unpowered trial", 6, "white")
    text(11, 20, "Both views look down from above. Rear sockets face the top of the page.", 4, "white", False)
    text(337, 11, "PIN 1", 4, "#ffe0a6", True, "end")
    dot(319, 9.6, 1.4, "white", "#ff8032")
    text(337, 20, "Orientation only", 4, "white", False, "end")
    for panel, offset in [(False, 34), (True, 207)]:
        svg.append(f'<g transform="translate(7 {offset})">')
        if panel:
            points = " ".join(f"{x},{y}" for x, y in locations("panel"))
            svg.append(f'<polygon points="{points}" stroke="{BLUE}" stroke-width=".4" fill="#eff5ff"/>')
            svg.append(f'<path d="M{split} 4v149" stroke="{BLUE}" stroke-width=".5" stroke-dasharray="2,1"/>')
            text(26, 30, "trialPL", 6, BLUE)
            text(242, 30, "trialPR", 6, BLUE)
            text(26, 40, "Empty lid  /  18 mounts", 4, BLUE)
            text(26, 49, "Wider pin 1 ends face the tray.", 4, INK, False)
            text(26, 56, "Turn the lid over to thread the cord.", 4, INK, False)
            for x, y, t in [
                (147, 40, "J4"),
                (204, 83, "J5"),
                (216, 40, "J6"),
                (295, 20, "J2"),
                (185, 94, "Seed"),
            ]:
                text(x, y, t, 3.8, BLUE, True, "middle")
            text(100, 120, "Trial split at X 168", 4, BLUE)
            text(220, 120, "The real controller is one board.", 4, INK, False)
        else:
            rect(12, 2.7, 94, 58, GREEN, "#edf8f3")
            rect(222, 33, 100, 100, GREEN, "#edf8f3")
            for key, ref, x, y, w, d in obstacles:
                if d:
                    rect(x - w / 2, y - d / 2, w, d, GREEN, "#bbded2")
                else:
                    dot(x, y, w / 2, GREEN, "#bbded2")
                if key == "W" or ref.startswith("K"):
                    text(x, y + 0.8, ref, 2.5, GREEN, True, "middle")
            text(23, 20, "trialW", 6, GREEN)
            text(239, 110, "trialA", 6, GREEN)
            for x, y, t in [
                (51, 34, "J4"),
                (64, 50, "J3"),
                (93, 54, "J24"),
                (55, 9, "SW1"),
                (234, 47, "J_PWR1"),
                (240, 55, "J_AUD1"),
                (280, 40, "J24"),
                (234, 72, "IN 1"),
                (234, 86, "IN 2"),
                (292, 114, "J_BP2"),
                (281, 126, "J_BYP1"),
            ]:
                if t:
                    text(x, y, t, 3.2, GREEN, True, "end" if t == "SW1" else "start")
            text(318, 61, "OUT 1", 3, GREEN, True, "end")
            svg.append('<path d="M315 63v12" stroke="#006b58" stroke-width=".3"/>')
            text(317, 96, "OUT 2", 3, GREEN, True, "end")
            text(120, 16, "Tray  /  8 mounts", 5, GREEN)
            text(120, 25, "Raised shapes face the lid.", 4, INK, False)
            text(120, 32, "Keep wire clear of the columns.", 4, INK, False)
            text(14, 86, "Cable rehearsal", 5, GREEN)
            for i, line in enumerate(
                [
                    "Thread cord through the small holes. Match the pin 1 recesses.",
                    "Leave the centre hole of W.J24 empty. Use W.J24 pins 1 and 3.",
                    "Mock up the plug bodies and bends before checking lid travel.",
                    "Keep the four RCA pairs separate from the six cable groups.",
                ]
            ):
                text(14, 97 + i * 8, line, 4, INK, False)
            text(14, 141, "Do not solder, power or install the trial plates in a working unit.", 4, ORANGE)
        for k, ref, n, x, y, d in holes:
            if (k == "P") != panel:
                continue
            if ref == "M3":
                dot(x, y, 3, BLUE if panel else GREEN, "none")
            dot(x, y, 1 if n == "1" else d / 2, INK, "#ff8032" if n == "1" else "white")
        svg.append("</g>")
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"
