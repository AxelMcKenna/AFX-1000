"""Generate the assembly map using the same plot coordinates as the two stencil files."""

from c18_stencil import DY, FOIL, PROFILE, ROOT, envelope, parsed


def draw():
    shapes = parsed((ROOT / "stencil" / FOIL).read_text())
    parts = [
        """<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="836" viewBox="0 0 1320 836">
<title>C18 shared stencil alignment. Top view from the front edge</title>
<defs><clipPath id="detail"><rect x="702" y="169" width="580" height="481" rx="14"/></clipPath></defs>
<rect width="1320" height="836" fill="#10191f"/>
<g font-family="DejaVu Sans, sans-serif" fill="#eef5f6">"""
    ]
    add = parts.append

    def text(x, y, s, size=18, color="#eef5f6", weight=400):
        add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{s}</text>')

    def rect(x, y, w, h, c, r=0):
        add(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{r}" fill="{c}"/>')

    gold = "#ffbd5f"
    green = "#85e8c2"
    gray = "#aec5cc"

    def foil(scale, x, y):
        points = " ".join(f"{x + a * scale:.2f},{y - b * scale:.2f}" for a, b in PROFILE)
        add(f'<polygon points="{points}" fill="#c3d4da" stroke="#eef5f6" stroke-width="1.5"/>')
        for n, obj in enumerate(shapes):
            x1, y1, x2, y2 = envelope(obj)
            rect(
                x + x1 * scale,
                y - y2 * scale,
                (x2 - x1) * scale,
                (y2 - y1) * scale,
                "#102634" if n < 106 else "#174c47",
                0.05 * scale,
            )

    text(38, 46, "AFX-1000C     /     C18     •     ASSEMBLY REVIEW", 17, green, 700)
    text(36, 96, "One stencil for power and touch", 37, weight=700)
    text(968, 90, "TOP VIEW    /    NOT TO SCALE", 17, gray)
    text(38, 146, "01    Support the foil at the board edge", 23, weight=700)
    text(702, 146, "02    Centre the tip over U15", 23, weight=700)
    rect(38, 169, 622, 481, "#263942", 14)
    rect(38, 169, 622, 188, "#13463f", 14)
    rect(38, 325, 622, 32, "#13463f")
    for idx in range(8):
        rect(350 + 4.45 * (77.5 + idx * 9 - 104 - 4), 357 - 4.45 * 24.5, 4.45 * 8, 4.45 * 13, "#287164", 2)
    foil(4.45, 350 - 4.45 * 50, 357 - 4.45 * DY)
    text(58, 203, "C12 panel", 18, green, 700)
    text(58, 342, "Front edge", 16)
    text(408, 202, "U15", 17, gold, 700)
    add('<path d="M399 199 H378 L365 213" fill="none" stroke="#ffbd5f" stroke-width="2"/>')
    text(422, 340, "Spare bare panel ↓", 16, gray)
    rect(145, 390, 180, 34, "#233841", 5)
    text(158, 413, "Mask power area", 17)
    text(702, 687, "Pin 1 faces the upper left", 21, gold, 700)
    text(702, 720, "Leave the centre clear. Inspect five separate deposits", 18, gray)
    text(702, 747, "on each side before placing the touch controller.", 18, gray)
    add('<g clip-path="url(#detail)">')
    rect(702, 169, 580, 481, "#13463f")
    x, y, s = 1035, 404, 49
    for name, a, b, w, h in [("C13", 102, 36, 2, 1.25), ("C12", 99, 31, 2, 1.25), ("R11", 100, 28, 1.6, 0.8)]:
        cx = x + (a - 104) * s
        cy = y + (32 - b) * s
        rect(cx - s * w / 2 - 17, cy - s * h / 2 - 3, s * w + 34, s * h + 6, "#95a6ac", 3)
        rect(cx - s * w / 2, cy - s * h / 2, s * w, s * h, "#162931", 2)
        text(cx - 19, cy + 6, name, 17)
    foil(s, x - 50 * s, y + 96 * s)
    add('<circle cx="991" cy="366" r="6" fill="#c36619"/>')
    add('<path d="M860 329 L899 329 L952 365" stroke="#ffbd5f" fill="none" stroke-width="3"/>')
    text(758, 336, "PIN 1", 20, gold, 700)
    text(1193, 622, "U15", 17, green, 700)
    add("</g>")
    text(38, 687, "Keep both boards flat and level", 21, green, 700)
    text(38, 720, "Rest the wide end on a spare bare board. Use a microscope", 18, gray)
    text(38, 747, "for final alignment. Keep the narrow end clear of C13.", 18, gray)
    rect(38, 776, 1244, 1, "#45606d")
    text(
        38,
        811,
        "0.10 mm foil     /     0.40 mm pitch     /     U15 centre 104 mm from left, 32 mm from front",
        17,
        gray,
    )
    text(1060, 811, "HOLD FABRICATION", 17, gold, 700)
    add("</g></svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    (ROOT / "assembly.svg").write_text(draw())
