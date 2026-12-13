"""Two-sheet engineering review drawn from the T4 evidence files."""

import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

root = Path(__file__).resolve().parent


def data(name):
    return json.loads((root / name).read_text())


for face in ("Regular", "Bold"):
    pdfmetrics.registerFont(TTFont(face, f"/usr/share/fonts/truetype/liberation/LiberationSans-{face}.ttf"))
p = Canvas(str(root / "review.pdf"), pagesize=(900, 600), invariant=True)
p.setTitle("AFX-1000  /  P06-T4  /  Power and thermal review")
ink, teal, dim, rust, light, white, gold = (
    "#102C40",
    "#006F70",
    "#435C6B",
    "#AB4020",
    "#EDF4F5",
    "#FFFFFF",
    "#D7853D",
)


def text(x, y, s, size=11, c=ink, b=False):
    face = "Bold" if b else "Regular"
    assert x + pdfmetrics.stringWidth(s, face, size) < 885, s
    p.setFillColor(HexColor(c))
    p.setFont(face, size)
    p.drawString(x, y, s)


def box(x, y, w, h, c):
    p.setFillColor(HexColor(c))
    p.rect(x, y, w, h, fill=1, stroke=0)


def line(x, y, a, b, c=dim, w=1):
    p.setStrokeColor(HexColor(c))
    p.setLineWidth(w)
    p.line(x, y, a, b)


def dot(x, y, r, c):
    p.setFillColor(HexColor(c))
    p.circle(x, y, r, stroke=0, fill=1)


def page(n, title, subtitle):
    box(0, 554, 900, 46, ink)
    text(
        35,
        572,
        "AFX–1000     /     HARDWARE ENGINEERING                                      P06–T4     /     POWER BOARD",
        12,
        white,
        True,
    )
    text(798, 572, f"0{n}   /   02", 12, white, True)
    text(35, 507, title, 28, ink, True)
    text(35, 481, subtitle, 13, dim)
    box(35, 39, 830, 1, dim)
    text(35, 17, "ENGINEERING TRIAL     /     FABRICATION AND POWER-UP ON HOLD", 10, rust, True)
    text(684, 17, "All dimensions in mm    •    Model only", 10, dim)


case = data("screen.json")["cases"]
cad = data("cad/layout.json")
page(
    1,
    "Two wider ceramic bases, unchanged tips",
    "The U102 base shifts away from U101. Fit the matching T4 shell and kit in the original installed coordinates.",
)
for x, ref in [(35, "P_U102"), (459, "P_U11")]:
    post = cad["posts"][ref]
    (w, h, z), (tw, th, zt) = post["levels_wh_top_mm"]
    a, b = post["base_xy_mm"]
    u, v = post["tip_xy_mm"]
    box(x, 262, 406, 195, light)
    text(x + 16, 431, ref + "   /   TOP VIEW", 11, teal, True)
    k = 20

    def rect(cx, cy, l, d, c):
        box(x + 88 + k * (cx - l / 2), 351 + k * (cy - d / 2), k * l, k * d, c)

    rect(0, 0, w + 1.6, h + 1.6, "#D4E1E5")
    rect(0, 0, w, h, teal)
    rect(u - a, b - v, tw, th, gold)
    text(x + 16, 274, "+Y toward front  ↓", 10, dim)
    for i, (title, label, c) in enumerate(
        [
            ("SHELL OPENING", f"{w + 1.6:.2f} × {h + 1.6:.2f}", dim),
            ("AlN BASE TO Z 6.20", f"{w:.2f} × {h:.2f}    at    {a:.2f}, {b:.2f}", teal),
            ("TIP TO Z 7.75", f"{tw:.2f} × {th:.2f}    at    {u:.2f}, {v:.2f}", rust),
        ]
    ):
        text(x + 178, 407 - 52 * i, title, 10, c, True)
        text(x + 178, 388 - 52 * i, label, 12, ink, True)
text(35, 231, "CONTACT TEMPERATURE AT 40 °C AMBIENT", 12, ink, True)
for a, label in [(35, "Site"), (142, "Case"), (300, "T3 full"), (403, "T4 full"), (508, "T4 dry 25%")]:
    text(a, 207, label, 11, dim, True)
for i, (ref, label) in enumerate([(r, l) for r in ["P_U102", "P_U11"] for l in ["nominal", "adverse"]]):
    row = case[label]["contacts"][ref]
    y = 181 - i * 26
    if not i % 2:
        box(35, y - 6, 556, 23, light)
    text(39, y, ref, 12, ink, True)
    text(142, y, label.capitalize(), 12)
    for x, key, c in [(300, "T3_C", dim), (403, "T4_C", teal), (508, "dry_quarter_C", rust)]:
        text(x, y, f"{row[key]:.1f} °C", 12, c, True)
text(619, 205, "WITNESS CHECK", 11, teal, True)
for i, s in enumerate(
    [
        "Keep both tips masked and insulated.",
        "Check full gel imprint and intact ceramic.",
        "A dry strip on the +X edge can erase",
        "most of the modeled improvement.",
        "Measure the case and junction margin",
        "separately on a loaded prototype.",
    ]
):
    text(619, 182 - i * 16, s, 11, ink)
text(
    35,
    60,
    "Nominal / adverse film coefficient 5 / 3 W/(m²·K)    •    Gel 0.15 / 0.21    •    Plate 648.7 g    •    Minimum new web 2.202",
    11,
    dim,
)
p.showPage()
page(
    2,
    "A third transfer via for the analog 5 V feed",
    "One copper-capped via in P_C254 pad 1 shares the current near U22. The output sense route stays separate up to the pad.",
)
check = data("inspection.json")
a, b = check["xy_mm"]
box(35, 194, 382, 260, light)
text(50, 431, "LAYER OVERLAY    /    BOARD XY", 11, teal, True)


# Use equal scales for the magnified view.
def point(x, y):
    return 76 + (x - 227.575) * 42, 407 - (y - 137.15) * 42


box(*point(227.575, 138.3), 2.7 * 42, 1.15 * 42, "#E5B97D")
text(202, 407, "P_C254.1   /   rear pad", 11, ink, True)
for key, pts in check["kelvin"]["sense_xy_mm"].items():
    for start, end in zip(pts, pts[1:]):
        line(*point(*start), *point(*end), ink, 4)
for t in [pts[0] for key, pts in check["kelvin"]["sense_xy_mm"].items() if key != "F.Cu"]:
    dot(*point(*t), 10, ink)
    dot(*point(*t), 5, white)
for t in [(232.06, 137.99), (233.592488, 141.009731)]:
    dot(*point(*t), 12.6, dim)
    dot(*point(*t), 6.3, white)
dot(*point(a, b), 12.6, teal)
dot(*point(a, b), 6.3, white)
text(182, 340, "New via", 11, teal, True)
line(180, 350, *point(a, b), teal, 1)
text(168, 284, "OUTS", 11, ink, True)
text(51, 215, "Grey    existing transfers", 10, dim, True)
text(439, 432, "LOCAL FEED AT 85 °C    /    P_U22.10 TO P_J24.1", 12, ink, True)
for x, s in [(439, "Cu / wall"), (555, "Grid"), (638, "Prior"), (721, "T4"), (796, "T4 peak")]:
    text(x, 403, s, 11, dim, True)
old = data("../../qualification/construction.json")["analog"]
new = data("feed.json")["analog"]
corners = data("corners.json")
rows = [(old[i], new[i]) for i in [1, 2, 4, 5]] + list(zip(corners["T3"]["rows"], corners["T4"]["rows"]))
for i, (before, row) in enumerate(rows):
    y = 374 - i * 26
    if i % 2 == 0:
        box(437, y - 6, 425, 23, light)
    c = teal if row["milliohms_85C"] < 1 else rust
    text(441, y, f"{row['outer_um']} / {row['wall_um']} µm", 11, ink, True)
    text(555, y, f"{row['pitch_mm']:.3f}", 11)
    text(638, y, f"{before['milliohms_85C']:.3f}", 11)
    text(721, y, f"{row['milliohms_85C']:.3f}", 11, c, True)
    text(796, y, f"{row['peak_via_fraction']:.1%}", 11)
text(439, 207, "Resistance in mΩ. Peak is the highest share through one via.", 11, dim)
text(35, 164, "PROCESS HOLD", 11, rust, True)
text(
    35,
    141,
    "Specify a 0.30 finished bore before resin fill, 0.60 land, planar copper caps on both faces and a solderable finish at P_C254.1.",
    12,
)
text(
    35,
    120,
    "Keep the other two filled U20 vias masked. Inspect all three caps, confirm the stack and barrel minima, then measure a coupon.",
    12,
)
text(
    35,
    85,
    "The 1 mΩ target applies only to the modeled local path. Connector, solder, full return loop and load transients remain outside the model.",
    11,
    dim,
)
text(
    35,
    63,
    "Two isolator ground warnings remain open. The signal board still needs the official ES9292QPRO package and stencil drawings.",
    11,
    dim,
)
p.showPage()
p.save()
