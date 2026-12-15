"""C48B A4 polarity and dry-fit guide. Face the back with the sockets at the top."""

import json

from c47_plug_card import AMBER, BLUE, GREEN, INK, PALE, sheet
from c48_design import ROOT


def drawing():
    parts = json.JSONDecoder().raw_decode((ROOT / "assembly.html").read_text().split("const boards=")[1])[0][
        2
    ]["parts"]

    def pos(ref):
        return [(x + 4, y + 4) for _, x, y, *_ in parts[ref]["pads"]]

    a, b = pos("C26")
    pins = pos("J4")
    assert a == (147.9, 39.4) and b == (145.42513, 41.87487)
    assert pins == [(163.5, 46), (161, 46), (158.5, 46), (156, 46)]
    s, text, line, rect, _ = sheet("C48B • C26 polarity and J4 gauge")

    def circle(x, y, r, fill, col=INK):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{col}" stroke-width=".35" fill="{fill}"/>')

    text(11, 14, "AFX-1000C   /   C48B    •    CONTROLLER", 3.55, GREEN, True)
    text(199, 14, "UNPOWERED REVIEW", 3.55, AMBER, True, "end")
    text(11, 26, "Fit C26 on the socket side", 6.8, INK, True)
    text(
        11, 35, "Rear edge at top. Look directly at the back. Pin 1 of J4 is on your left in both views.", 3.5
    )

    def plan(scale, x0, y0):
        def xy(x, y):
            return x0 + (163.5 - x) * scale, y0 + (y - 46) * scale

        x, y = xy(166.5, 42)
        rect(x, y, 13.5 * scale, 8 * scale, PALE, INK)
        cx, cy = xy((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        circle(cx, cy, 4.76 * scale, "#fff2dc", AMBER)
        if scale > 1:
            circle(cx, cy, 4.25 * scale, "#ffe2ac", AMBER)
            for name in ["DS1", "DS2"]:
                for u, v in pos(name):
                    px, py = xy(u, v)
                    if 15 < px < 195 and 50 < py < 125:
                        circle(px, py, 3.4, "#cedade", "#8ba0af")
            text(23, 61, "Display tails", 3.3, INK, True)
        for i, (x, y) in enumerate(pins):
            px, py = xy(x, y)
            col = [INK, INK, AMBER, BLUE][i]
            if not i:
                rect(px - scale * 0.85, py - scale * 0.85, scale * 1.7, scale * 1.7, col)
            else:
                circle(px, py, 0.8 * scale, col, col)
            if scale > 1:
                text(px, py + 1.25, i + 1, 3.5, "white", True, "middle")
        px, py = xy(*a)
        s.append(
            f'<rect x="{px - 0.8 * scale}" y="{py - 0.8 * scale}" width="{1.6 * scale}" height="{1.6 * scale}" rx="{0.25 * scale}" fill="{AMBER}" transform="rotate(45 {px} {py})"/>'
        )
        qx, qy = xy(*b)
        circle(qx, qy, 0.8 * scale, BLUE, BLUE)
        if scale > 1:
            text(px, py + 1.4, "+", 4.2, "white", True, "middle")
            text(qx, qy + 1.4, "−", 4.2, "white", True, "middle")
            text(x0 + 2.5 * scale, y0 + 3.1 * scale, "J4   /   XH4", 3.55, INK, True, "middle")
            text(cx, cy - 2.45 * scale, "C26", 3.7, AMBER, True, "middle")

    text(11, 47, "Polarity   /   5×", 4.1, INK, True)
    plan(5, 48, 127)
    text(11, 160, "1   +   Rounded square to J4 pin 3", 3.9, AMBER, True)
    text(105, 160, "2   −   Stripe to round pad, J4 pin 4", 3.9, BLUE, True)
    text(
        11,
        169,
        "470 µF  /  16 V   •   Rubycon 16ZLH470MEFC8X11.5   •   One part only. Keep the wires intact.",
        3.35,
    )
    line([(11, 179), (199, 179)], "#c5d6df")
    text(11, 190, "Gauge position   /   Actual size", 4.1, INK, True)
    plan(1, 23, 212)
    for j, msg in enumerate(
        [
            "Align the four holes on trialPL from the socket side.",
            "Centre capFit on the orange circle. Tape it to the plate.",
            "Fit plugPJ4. Check the gap with both gauges in place.",
            "Remove every gauge before fitting real parts.",
        ]
    ):
        text(62, 199 + 7 * j, msg, 3.35, INK, j == 3)
    rect(11, 231, 188, 26, PALE)
    text(16, 239, "Before closing the lid", 3.8, GREEN, True)
    text(16, 246, "Check display tails, vent clearance and release by the plug housing at 30 mm lift.", 3.35)
    text(
        16, 253, "Disconnect both USB leads and verify discharge. Do not fit a capacitor on the cable.", 3.35
    )
    text(11, 267, "Print A4 at 100%. Check the bar with a ruler before using the gauge view.", 3.35)
    line([(11, 281), (111, 281)])
    for j in range(11):
        line([(11 + j * 10, 281), (11 + j * 10, 277 if j % 5 == 0 else 279)])
    text(116, 282, "100 mm", 3.5, INK, True)
    text(199, 282, "ENGINEERING HOLD", 3.35, AMBER, True, "end")
    return "\n".join(s + ["</g></svg>"]) + "\n"
