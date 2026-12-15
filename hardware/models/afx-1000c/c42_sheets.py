"""A4 registration sheets. One shared coordinate frame, clipped to overlapping pages."""

INK = "#112738"
GREEN = "#006b58"
BLUE = "#2556af"
ORANGE = "#b34f19"
FAINT = "#a3b4bf"


def sheet(right, mounts, wires, panel, revisions=("C42", "C40")):
    origin = 144 if right else 0
    page = "02    /    RIGHT" if right else "01    /    LEFT"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
        '<rect width="210" height="297" fill="white"/>',
        '<g font-family="DejaVu Sans" fill="#112738" stroke-linejoin="round">',
    ]

    def label(x, y, t, size=3, color=INK, bold=False, anchor="start"):
        weight = 700 if bold else 400
        svg.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{weight}">{t}</text>'
        )

    def line(x, y, a, b, c=INK, width=0.25):
        svg.append(f'<path d="M{x},{y} L{a},{b}" stroke="{c}" stroke-width="{width}" fill="none"/>')

    def rect(x, y, w, h, c, fill="none", r=0):
        svg.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{c}" stroke-width=".3"/>'
        )

    def dot(x, y, r, c, fill="none"):
        svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{c}" stroke-width=".25" fill="{fill}"/>')

    def cross(x, y, r, c):
        line(x - r, y, x + r, y, c, 0.17)
        line(x, y - r, x, y + r, c, 0.17)

    label(
        10,
        14,
        f"AFX–1000C     /     {revisions[0]}     +     {revisions[1]} S2     +     C21",
        3,
        GREEN,
        True,
    )
    label(200, 14, page, 3, INK, True, "end")
    label(10, 25, "Chassis registration", 7, INK, True)
    label(200, 24, "HOLD    /    UNPOWERED", 3, ORANGE, True, "end")
    label(10, 33, "Top view through panel    /    rear sockets along top    /    all dimensions in mm", 3)
    svg += [
        '<clipPath id="page"><rect x="9" y="37" width="192" height="177"/></clipPath>',
        f'<g clip-path="url(#page)"><g transform="translate({10 - origin},47)">',
    ]
    rect(0, 0, 334, 157, INK, r=5)
    for x, y, w, h in [(12, 2.7, 94, 58), (222, 33, 100, 100)]:
        rect(x, y, w, h, GREEN, "#edf8f3")
    svg.append(
        '<polygon points="'
        + " ".join(f"{x},{y}" for x, y in panel)
        + '" stroke="'
        + BLUE
        + '" stroke-width=".28" stroke-dasharray="2,1" fill="none"/>'
    )
    for x in [150, 181]:
        for y in [-5, 162]:
            cross(x, y, 3, INK)
            dot(x, y, 1.4, INK)
    for x, t in [
        (35.5, "POWER"),
        (63.5, "RUN"),
        (162, "SERVICE"),
        (235, "IN L"),
        (259, "IN R"),
        (294, "OUT L"),
        (318, "OUT R"),
    ]:
        line(x, -2, x, 2, ORANGE, 0.6)
        label(x, -4, t, 2.6, ORANGE, True, "middle")
    rect(178, 24, 16, 60, FAINT)
    line(186, 0, 186, 157, FAINT)
    label(182, 117, "JOIN", 2.6, INK, True, "middle")
    rect(117, 36, 28, 19, ORANGE, "#fff2e8")
    label(131, 44, "470 µF", 3, ORANGE, True, "middle")
    label(131, 50, "P.J4", 2.8, ORANGE, False, "middle")
    label(23, 26, "W   /   POWER", 3.8, GREEN, True)
    label(23, 31, "94 × 58", 3, GREEN)
    label(237, 105, "A   /   INSERT", 3.8, GREEN, True)
    label(237, 111, "100 × 100", 3, GREEN)
    label(40, 93, "P   /   PANEL", 3.8, BLUE, True)
    label(40, 99, "326 × 149", 3, BLUE)
    for row in wires:
        for k, n in [("from", 1), ("to", 2)]:
            dot(
                float(row[f"x{n}"]),
                float(row[f"y{n}"]),
                0.54,
                BLUE if row[k][0] == "P" else GREEN,
                INK if row["pin" if n == 1 else "target_pin"] == "1" else "white",
            )
    for x, y, t in [
        (50, 45, "J4"),
        (64, 49, "J3"),
        (93, 55 if revisions[1] == "C45B" else 52, "J24"),
        (228, 55, "5 V"),
        (272, 47, "24 V"),
        (251, 56, "AUDIO"),
        (304, 103, "RELAY"),
        (292, 122, "DRY"),
        (154, 53, "J4"),
        (196, 86, "J5"),
        (208, 51, "J6"),
        (297, 23, "J2"),
    ]:
        label(x, y, t, 2.6, BLUE if t in {"J2", "J5", "J6"} or x == 154 else GREEN, True)
    for r in mounts:
        x, y = float(r["x"]), float(r["y"])
        c = {"P": BLUE, "case": INK}.get(r["board"], GREEN)
        dot(x, y, 3, c)
        dot(x, y, 1.7 if r["board"] == "case" else 1.6, c, "white")
        cross(x, y, 2.4, c)
    svg += ["</g></g>"]
    for x, c, t in [(13, INK, "Case   ×8"), (58, BLUE, "Panel   ×18"), (102, GREEN, "Lower boards   ×8")]:
        dot(x, 222, 2.5, c)
        cross(x, 222, 1.8, c)
        label(x + 5, 223, t, 3, c, True)
    dot(158, 222, 0.6, INK, INK)
    label(161, 223, "Pin 1", 3, INK, True)
    label(10, 234, "A4    /    Print actual size", 3.7, INK, True)
    label(10, 241, "Check both 100 mm bars. Trim the left page at the join line.", 3)
    label(10, 247, "Overlay on the right page. Match both pairs of targets before taping.", 3)
    label(10, 255, "Mark gross offsets only. Verify each boss and blind depth on the part.", 3)
    label(10, 261, "The nominal M3 clearance is just 0.10 mm per side on each board.", 3)
    label(10, 267, "Never use this sheet as a drill guide or to force alignment.", 3, ORANGE, True)
    for x, y, dx, dy in [(12, 282, 1, 0), (203, 183, 0, 1)]:
        line(x, y, x + dx * 100, y + dy * 100)
        for i in range(11):
            u, v = x + i * 10 * dx, y + i * 10 * dy
            h = 2 if i % 5 == 0 else 1
            line(u - h * dy, v - h * dx, u + h * dy, v + h * dx)
    label(116, 283, "100 mm", 3, INK, True)
    label(198, 288, "100 mm", 2.8, INK, True, "end")
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"
