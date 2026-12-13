"""Render reference paths from the native audit in KiCad front coordinates."""

from pathlib import Path
import json

here = Path(__file__).resolve().parent
paths = json.loads((here / "audit.json").read_text())["paths"]
items = [
    ("14", "ADC 1", 212, 213, "#bd4717"),
    ("21", "ADC 2", 214, 215, "#007767"),
    ("6", "DAC", 203, 204, "#2361bd"),
]
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="630" viewBox="0 0 1160 630" font-family="DejaVu Sans, sans-serif">',
    "<title>S07 codec reference connections compared with S06</title>",
]
ink = "#132c40"


def txt(x, y, t, size=15, c=ink, b=400):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{b}" fill="{c}">{t}</text>')


def box(x, y, w, h, c):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')


def circle(x, y, r, c):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')


box(0, 0, 1160, 630, "#ffffff")
txt(28, 37, "AFX–1000    /    S07     +     ES9292QPRO", 16, "#007767", 700)
txt(28, 78, "Codec reference routing", 32, ink, 700)
txt(895, 42, "ENGINEERING TRIAL ONLY", 15, "#a64315", 700)
for offset, phase, title, ox, oy, scale in [
    (28, "before", "S06 trial", 73, 41, 10),
    (433, "after", "S07 detail", 83, 63, 21),
]:
    txt(offset, 124, title, 20, ink, 700)
    box(offset, 140, 388, 390, "#edf4f7")

    def project(p):
        return offset + (p[0] - ox) * scale, 140 + (p[1] - oy) * scale

    for i in range(1, 19):
        box(offset + i * 20, 140, 1, 390, "#e1ebef")
        box(offset, 140 + i * 20, 388, 1, "#e1ebef")
    x, y = project([92, 72])
    size = 7 * scale
    box(x - size / 2, y - size / 2, size, size, ink)
    for i in range(12):
        for sign in [-1, 1]:
            box(
                x + sign * 3.44 * scale - 0.4 * scale,
                y + (i - 5.5) * 0.5 * scale - 0.12 * scale,
                0.8 * scale,
                0.24 * scale,
                "#98b2bf",
            )
            box(
                x + (i - 5.5) * 0.5 * scale - 0.12 * scale,
                y + sign * 3.44 * scale - 0.4 * scale,
                0.24 * scale,
                0.8 * scale,
                "#98b2bf",
            )
    txt(x - 23, y + 5, "A_U201", 12, "white", 700)
    for n, label, a, b, c in items:
        for ref in [b, a]:
            pts = paths[n][phase][f"A_C{ref}.1"]["xy_mm"]
            coords = " ".join("%.2f,%.2f" % project(pt) for pt in pts)
            for width, col in [(7, "white"), (3.3, c)]:
                svg.append(
                    f'<polyline points="{coords}" stroke="{col}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
                )
    for n, label, a, b, c in items:
        for ref in [b, a]:
            row = paths[n][phase][f"A_C{ref}.1"]
            pts = row["xy_mm"]
            for p, l in zip(pts, row["layers"]):
                if l == "via":
                    circle(*project(p), 5, c)
                    circle(*project(p), 2.7, "white")
            circle(*project(pts[0]), 3.8, c)
            x, y = project(pts[-1])
            box(x - 4, y - 4, 8, 8, c)
            if phase == "after":
                dx, dy = {
                    212: (-1, 21),
                    213: (10, 4),
                    214: (10, -22),
                    215: (10, 4),
                    203: (-45, 23),
                    204: (11, 4),
                }[ref]
                txt(x + dx, y + dy, "C" + str(ref), 13, c, 700)
    box(offset + 16, 502, 5 * scale, 3, ink)
    txt(offset + 16, 494, "5 mm", 13)
for j, (n, label, a, b, c) in enumerate(items):
    y = 168 + j * 125
    txt(844, y, label + "   /   Pin " + n, 17, c, 700)
    for i, ref in enumerate([a, b]):
        txt(844, y + 26 + 39 * i, "100 nF" if not i else "1 µF", 14)
        lengths = [paths[n][phase][f"A_C{ref}.1"]["planar_mm"] for phase in ["before", "after"]]
        txt(915, y + 26 + 39 * i, "%.1f  →  %.1f mm" % tuple(lengths), 16, ink, 700)
    box(844, y + 93, 280, 1, "#d8e3eb")
txt(28, 565, "●  Codec pin       ○  Through via       ■  Reference capacitor pad 1", 15, ink, 700)
txt(
    28,
    601,
    "Front projection across copper layers at two scales. Lengths include pad joins and exclude vertical travel. Ground returns are omitted.",
    14,
)
(here / "references.svg").write_text("\n".join(svg + ["</svg>"]) + "\n")
