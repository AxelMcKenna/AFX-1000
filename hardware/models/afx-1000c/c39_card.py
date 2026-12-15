"""C39 gain relay locator. Direct component-side coordinates from KiCad."""

from html import escape


def card(parts):
    navy, teal, amber = "#172d42", "#08746c", "#ac4316"
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 1414 1000">',
        '<title>C39 insert relay orientation and test points</title><rect width="1414" height="1000" fill="white"/>',
        '<g font-family="DejaVu Sans, sans-serif">',
    ]

    def label(x, y, t, sz=20, c=navy, bold=False, anchor="start"):
        weight = 700 if bold else 400
        s.append(
            f'<text x="{x:g}" y="{y:g}" fill="{c}" text-anchor="{anchor}" font-size="{sz}" font-weight="{weight}">{escape(t)}</text>'
        )

    def box(x, y, w, h, fill, r=5):
        s.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" rx="{r}"/>')

    label(58, 60, "AFX–1000C    /    C39     +     INSERT     /     COMPONENT SIDE", 22, teal, True)
    label(1356, 60, "ENGINEERING HOLD", 21, amber, True, "end")
    label(58, 123, "Gain relay orientation", 48, navy, True)
    label(58, 168, "Both coil ends face the top edge. Use only the C39 stencil and placement file.", 24)
    box(58, 200, 1298, 460, "#eff4f6", 12)

    def sx(x):
        return 707 + (x - 41.5) * 30

    def sy(y):
        return 430 + (y - 42) * 30

    for x in (25, 30, 35, 40, 45, 50, 55, 60):
        label(sx(x), 232, str(x), 17, "#476678", False, "middle")
        box(sx(x), 247, 1, 374, "#d4dfe4", 0)
    for y in (38, 42, 46):
        box(108, sy(y), 1206, 1, "#d4dfe4", 0)
        label(76, sy(y) + 5, str(y), 17, "#476678")
    for r in ("K2", "K3", "R540", "R541", "Q2", "C35", "R430"):
        pads = parts[r]["pads"]
        x = sum(p[1] for p in pads) / len(pads)
        y = sum(p[2] for p in pads) / len(pads)
        relay = r.startswith("K")
        ballast = r in ("R540", "R541")
        if relay:
            box(sx(x) - 90, sy(y) - 150, 180, 300, navy)
            box(sx(x) - 38, sy(y) - 136, 76, 8, "white", 2)
            label(sx(x), sy(y) - 13, r, 32, "white", True, "middle")
            label(sx(x), sy(y) + 20, "IM21GR", 19, "white", True, "middle")
            label(sx(x), sy(y) + 49, "3 V", 17, "#c4dde8", False, "middle")
            label(sx(x), 621, "Pin 1   (" + str(int(x - 3)) + ", 38.2) mm", 18, navy, True, "middle")
        for n, u, v, w, h, _ in pads:
            col = (
                (amber if n == "1" else teal if n == "8" else "#97abba")
                if relay
                else teal
                if ballast
                else "#bfced6"
            )
            box(sx(u) - w * 15, sy(v) - h * 15, w * 30, h * 30, col, 2)
            if relay:
                text = {"1": "1 +", "8": "8 −"}.get(n, n)
                label(sx(u), sy(v) + 6, text, 16, "white" if n in ("1", "8") else navy, True, "middle")
        if ballast:
            dx, dy = (0, 53) if r == "R540" else (0, -82)
            label(sx(x) + dx, sy(y) + dy, r, 19, teal, True, "middle")
        if r == "Q2":
            label(sx(x), sy(y) + 9, r, 16, navy, True, "middle")
    for x, num, title, lines in [
        (
            58,
            "01",
            "Check both markings",
            ["TE 2-1462039-6, gull wing", "Positive pin 1 at upper left", "Return pin 8 at upper right"],
        ),
        (
            505,
            "02",
            "Match each resistor",
            [
                "K2.8 to R540.1   /   K3.8 to R541.1",
                "82 Ω each, 1206 high power",
                "Both pad 2 ends join Q2.3",
            ],
        ),
        (
            957,
            "03",
            "Verify both channels",
            ["K2 opens 3–2 and 6–7", "K3 closes 3–4 and 6–5", "Check return to MAIN as well"],
        ),
    ]:
        label(x, 726, num, 21, teal, True)
        label(x + 47, 726, title, 23, navy, True)
        for j, line in enumerate(lines):
            label(x, 773 + j * 34, line, 20)
    box(58, 895, 1298, 2, "#bfced6")
    label(
        58,
        937,
        "DETAIL ONLY     /     Coordinates in mm from the top left. Some components omitted. Do not scale.",
        19,
    )
    label(
        58,
        970,
        "Unplug before service. Never apply the 5 V feed directly to a 3 V winding.",
        19,
        amber,
        True,
    )
    s.append("</g></svg>")
    return "\n".join(s) + "\n"
