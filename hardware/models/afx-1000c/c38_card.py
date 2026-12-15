"""Generate an orientation card from the audited KiCad footprint positions."""


def card(parts):
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 1414 1000">',
        '<title>C38 insert supply orientation, component side</title><rect width="1414" height="1000" fill="white"/>',
        '<g font-family="DejaVu Sans, sans-serif">',
    ]
    navy, teal, rust = "#182b40", "#00716f", "#a74514"

    def label(x, y, t, size=21, color=navy, bold=0, anchor="start"):
        s.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{anchor}">{t}</text>'
        )

    def rect(x, y, w, h, c, r=8):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>')

    label(40, 56, "AFX-1000C   /   C38 insert power entry", 35, navy, 1)
    label(1370, 54, "EVALUATION ONLY     •     HOLD FABRICATION", 19, rust, 1, "end")
    label(
        40,
        97,
        "Top view. Selected pads only. Coordinates in mm from the top left of the board, X right and Y down.",
        22,
    )
    rect(40, 133, 630, 754, navy)
    label(70, 179, "A   /   UPPER LEFT CORNER", 20, "white", 1)
    for ref, x, y in [
        ("F1", 10, 7.95),
        ("J_PWR1", 8, 13.25),
        ("C504", 14, 11.4),
        ("U39", 14, 14.9),
        ("C501", 11, 19),
        ("C500", 11.25, 25),
    ]:
        pads = parts[ref]["pads"]
        cy = 215 + (y - 6) * 32
        # Uniform scale on both axes.
        cx = 106 + (x - 5) * 32
        for num, px, py, w, h, net in pads:
            a, b = 106 + (px - 5) * 32, 215 + (py - 6) * 32
            fill = {"FUSED5": "#ffbe73", "+5V": "#5ee0c2", "VIN5": "#ffdf9e", "GND": "#c5d0dd"}.get(
                net, "#aaa3d6"
            )
            rect(a - w * 16, b - h * 16, w * 32, h * 32, fill, 3)
            label(a, b + 5, num, 15, navy, 1, "middle")
        if ref == "U39":
            rect(cx - 48, cy - 14, 96, 28, "#465f77", 4)
            label(cx, cy + 6, "LTAEN", 15, "white", 1, "middle")
            s.append(f'<circle cx="{cx + 39}" cy="{cy - 6}" r="4" fill="#ffbe73"/>')
        dx, dy = {
            "F1": (0, -47),
            "J_PWR1": (0, 102),
            "U39": (78, 7),
            "C504": (78, 7),
            "C501": (0, 54),
            "C500": (0, -45),
        }[ref]
        label(cx + dx, cy + dy, ref, 20, "white", 1, "start" if dx else "middle")
    label(713, 167, "U39   /   LTC4411ES5#TRPBF", 26, teal, 1)
    label(713, 208, "Check the reel and LTAEN marking.", 21)
    label(713, 242, "Pin 1 is the upper right pad, next to C504.", 21, rust, 1)
    for i, (pin, net, note) in enumerate(
        [
            ("1", "IN", "FUSED5   •   X 14.95, Y 13.7625"),
            ("2", "GND", "Ground"),
            ("3", "CTL", "Grounded to enable"),
            ("4", "STAT", "Isolated pad. Leave open."),
            ("5", "OUT", "+5V   •   X 14.95, Y 16.0375"),
        ]
    ):
        y = 270 + 59 * i
        rect(712, y, 662, 53, "#eff4f6", 4)
        label(737, y + 34, pin, 21, navy, 1)
        label(797, y + 34, net, 21, navy, 1)
        label(914, y + 34, note, 20)
    label(713, 617, "C504   /   4.7 µF   •   35 V X7R", 25, teal, 1)
    label(713, 657, "Use the same TDK part as W.C2 and W.C4.", 21)
    label(713, 691, "Keep C501 at 100 nF and C500 at 100 µF.", 21)
    label(713, 757, "Unpowered inspection", 25, teal, 1)
    label(713, 797, "Check F1.2 to U39.1 and U39.5 to C500.1.", 21)
    label(713, 831, "Inspect the pin 4 gap and both ground joints.", 21)
    label(713, 865, "Reject bridges across the diode or fuse.", 21)
    label(
        40,
        940,
        "Disconnect all sources and verify discharge before inspection. Use the C38 placement files for this board.",
        22,
        rust,
        1,
    )
    return "\n".join(s + ["</g></svg>", ""])
