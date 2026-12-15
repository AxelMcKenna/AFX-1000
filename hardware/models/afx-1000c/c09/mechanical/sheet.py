"""Combine the face, fit template and decal art at print scale using Inkscape and PyMuPDF."""

import subprocess
import sys
import tempfile
from pathlib import Path

import fitz

folder = tempfile.TemporaryDirectory()
work = Path(folder.name)
for art in ("legends", "fit", "caps"):
    subprocess.run(
        [
            "inkscape",
            Path(__file__).with_name(art + ".svg"),
            "--export-filename=" + str(work / ("mechanical-" + art + ".pdf")),
        ],
        check=True,
    )

mm = 72 / 25.4
d = fitz.open()
p = d.new_page(width=420 * mm, height=297 * mm)
navy = (0.064, 0.13, 0.18)
green = (0, 0.38, 0.35)


def text(x, y, value, size=11, bold=False, tint=navy):
    p.insert_text((x * mm, y * mm), value, fontsize=size, fontname="hebo" if bold else "helv", color=tint)


def place(name, x, y, w, h):
    s = fitz.open(work / f"mechanical-{name}.pdf")
    assert abs(s[0].rect.width / mm - w) < 0.01 and abs(s[0].rect.height / mm - h) < 0.01
    p.show_pdf_page(fitz.Rect(x * mm, y * mm, (x + w) * mm, (y + h) * mm), s, 0)


text(43, 21, "AFX-1000C   /   C09", 19, True)
text(43, 28, "PANEL ARTWORK     /     334 x 157 mm", 10, True, green)
text(280, 20, "A3 landscape    /    Print at actual size    /    100%", 11, True)
text(280, 27, "Measure the 100 mm line before cutting. Disable page scaling.")
place("legends", 43, 36, 334, 157)
text(43, 207, "01    /    Fit coupon     88 x 55 mm", 12, True, green)
place("fit", 43, 212, 88, 55)
text(146, 207, "02    /    Keycap decals     10 mm diameter", 12, True, green)
place("caps", 146, 212, 121, 37)
text(146, 257, "Rows follow the wiring table from KEY00 through KEY28.")
text(146, 263, "Cut to the circle. Centre each decal on the corresponding key.")
text(280, 207, "03    /    Alignment", 12, True, green)
for i, line in enumerate(
    [
        "Remove white cutouts in the face and fit template.",
        "Keep the X-Pad film continuous across all eight zones.",
        "Check the case seam, the lever posts and the through",
        "holes on the unbonded overlay before applying it.",
        "Use the same film thickness for the test piece.",
    ]
):
    text(280, 217 + 6 * i, line)
for x in [277, 377]:
    p.draw_line((x * mm, 253 * mm), (x * mm, 259 * mm), color=navy, width=0.7)
p.draw_line((277 * mm, 256 * mm), (377 * mm, 256 * mm), color=navy, width=0.7)
text(319, 263, "100 mm", 10, True)
text(
    43,
    281,
    "PROTOTYPE     /     Mechanical fit evaluation only. Complete fabrication and powered operation await engineering review.",
    10,
    True,
    green,
)
d.save(sys.argv[1], garbage=4, deflate=True)
folder.cleanup()
