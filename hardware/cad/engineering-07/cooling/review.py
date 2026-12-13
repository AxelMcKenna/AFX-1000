"""Generate the cooling review from the same CAD and calculation schedules."""

import numpy as np
from design import HERE, read, sections
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from thermal import solve

for weight in ["Regular", "Bold"]:
    pdfmetrics.registerFont(
        TTFont(weight, f"/usr/share/fonts/truetype/liberation/LiberationSans-{weight}.ttf")
    )

d = read(HERE / "layout.json")
t = read(HERE / "thermal.json")
pdf = Canvas(str(HERE / "review.pdf"), pagesize=(900, 600), invariant=True)
pdf.setTitle("AFX-1000   /   S07 + P06   /   Cooling review")
ink = "#152736"
muted = "#50687B"
blue = "#036F78"
orange = "#B53D18"
grey = "#DFE9EE"


def text(x, y, s, size=11, c=ink, b=False):
    pdf.setFillColor(HexColor(c))
    pdf.setFont("Bold" if b else "Regular", size)
    pdf.drawString(x, y, s)


def rect(x, y, w, h, c):
    pdf.setFillColor(HexColor(c))
    pdf.rect(x, y, w, h, fill=1, stroke=0)


def page(n, title):
    text(36, 562, "AFX-1000     /     S07  +  P06-T2     /     THERMAL DESIGN", 10, blue, True)
    text(710, 562, "ENGINEERING REVIEW     /     0" + str(n), 9, muted, True)
    text(35, 514, title, 28, ink, True)
    rect(36, 42, 828, 1, grey)
    text(
        36,
        22,
        "FABRICATION HOLD     /     Verify fit, insulation and temperatures on a physical prototype before release.",
        10,
        orange,
        True,
    )


def para(x, y, lines):
    for l in lines:
        text(x, y, l, 11, muted)
        y -= 16


page(1, "A direct heat path through the plastic floor")
pdf.drawImage(str(HERE / "underside.jpg"), 36, 157, 526, 337)
text(36, 133, "Underbody CAD study    /    Feet and heat sink facing up", 11, ink, True)
para(
    36,
    112,
    [
        "The two side fans still move air across the boards. The separate fin channels below",
        "the shell rely on room air. Keep both ends clear and use a hard, flat surface.",
    ],
)
for y, k, v in [
    (
        467,
        "10 ceramic posts",
        [
            "Aluminum nitride electrically separates",
            "the rear contacts from the metal plate.",
            "Two stepped posts spread heat near",
            "U20 and U101.",
        ],
    ),
    (
        345,
        "294 × 172 mm plate",
        [
            "The 3.5 mm aluminum base carries 49",
            "interrupted rows of 18 mm fins. The",
            "bare sink weighs about 649 g.",
        ],
    ),
    (
        234,
        "29.5 mm below the shell",
        [
            "Four screw-mounted feet leave 8 mm",
            "under the fins. Check the added height,",
            "load, stability and chassis deflection.",
        ],
    ),
    (
        121,
        "What remains open",
        ["Measure U20 first. Confirm usable fan", "flow and fault response with the lid on."],
    ),
]:
    text(592, y, k, 16, ink, True)
    para(592, y - 23, v)
pdf.showPage()
page(2, "Ceramic contacts and mounting geometry")
text(36, 477, "U20 SECTION    /    NOMINAL HEIGHTS IN MM", 10, blue, True)


# Section along X, Z up. The Z origin is the mating face of the plate.
def box(x, w, z, h, c):
    rect(170 + (x - w / 2) * 22, 247 + z * 22, w * 22, h * 22, c)


box(0, 12, -3.5, 3.5, muted)
for x in [-4.9, 4.9]:
    box(x, 2.2, 0, 2.8, grey)
box(0, 6, 0, 0.05, orange)
z = 0.05
for w, h, top in sections("P_U20", d["contacts"]["P_U20"]["size"]):
    box(0, w, z, top - z, "#80C8C4")
    z = top
box(0, 4.4, 7.75, 0.15, orange)
box(0, 12, 7.9, 1.6, blue)
text(48, 435, "P06", 11, "#FFFFFF", True)
text(48, 181, "6061-T6", 11, "#FFFFFF", True)
text(155, 293, "AlN", 13, ink, True)
for y, label in [
    (436, "7.90   Board underside"),
    (413, "7.75   Tip under 0.15 gel"),
    (379, "6.20   Upper shoulder"),
    (336, "4.20   Lower shoulder"),
    (304, "2.80   Floor top"),
    (247, "0.00   Plate face"),
    (168, "-3.50   Fin roots"),
]:
    text(310, y, label, 10, ink, True)
text(460, 477, "POST CENTRES AND TIP DIMENSIONS    /    MM", 10, blue, True)
for x, l in zip([460, 530, 612, 694, 798], ["Part", "X", "Y", "Tip X × Y", "Load W"]):
    text(x, 447, l, 10, muted, True)
for i, (n, c) in enumerate(d["contacts"].items()):
    y = 419 - i * 25
    if i % 2 == 0:
        rect(454, y - 7, 409, 23, "#F0F5F6")
    x0, y0 = c["center"]
    w, h = c["size"]
    for x, v in zip(
        [460, 530, 612, 694, 798],
        [n[2:], f"{x0:.2f}", f"{y0:.2f}", f"{w:.1f} × {h:.1f}", f"{c['watts']:.3f}"],
    ):
        text(x, y, v, 11, ink, x == 460)
text(460, 149, "Board coordinates, +Y toward the front. All other posts are straight.", 10, muted)
para(
    36,
    109,
    [
        "U20 has a 6 × 6 base and 5 × 3.6 shoulder. U101 steps from 3.4 × 3.2 to its tip at Z 4.20. Allow a 0.05 adhesive layer below every post.",
        "Fixture the posts to the board datum. Inspect registration within ±0.20 per axis, gel spread within 0.10 per edge and final gap 0.07 to 0.23.",
        "Tap the 16 pilot bores M3 × 0.5. Verify screw retention, nut access and insulation before installing the boards.",
    ],
)
pdf.showPage()
page(3, "U101 now has the hottest modeled contact")
_, grid = solve(d, 5)
palette = np.array([[28, 53, 91], [11, 118, 146], [41, 172, 159], [244, 207, 100], [211, 78, 40]])


def heatmap(g):
    colors = np.stack([np.interp(g, np.linspace(43, 50, 5), p) for p in palette.T], axis=-1)
    colors[np.isnan(g)] = [255, 255, 255]
    return ImageReader(Image.fromarray(colors.astype("uint8")))


text(36, 474, "PEAK PLATE TEMPERATURE    /    40 °C AMBIENT", 10, blue, True)
pdf.drawImage(heatmap(grid), 36, 222, width=400, height=234)
pdf.drawImage(heatmap(np.linspace(43, 50, 240)[None, :]), 36, 200, width=400, height=8)
for i, l in enumerate(["43", "45.3", "47.7", "50 °C"]):
    text(36 + i * 126, 181, l, 10, muted)
text(36, 157, "Plate seen from above at h = 5 W/(m²·K). White areas are holes.", 10, muted)
for i, case in enumerate(t["cases"]):
    x = 36 + i * 103
    text(x, 115, f"h = {case['h']}", 10, blue, True)
    text(x, 86, f"{case['peak_base_C']:.1f} °C", 17, ink, True)
text(470, 474, "BOARD-SIDE GEL TEMPERATURE    /    °C", 10, blue, True)
for x, l in zip([470, 540, 640, 741], ["Part", "K/W¹", "Nominal", "Adverse"]):
    text(x, 449, l, 10, muted, True)
for i, (n, c) in enumerate(t["contacts"].items()):
    y = 425 - i * 21
    for x, v in zip(
        [470, 540, 640, 741],
        [
            n[2:],
            f"{c['stack_K_W']:.2f}",
            f"{c['hot_face_at_h5_C']:.1f}",
            f"{c['adverse_hot_face_at_h3_C']:.1f}",
        ],
    ):
        text(x, y, v, 11, orange if n in {"P_U20", "P_U101"} else ink, n == "P_U20")
para(
    470,
    201,
    [
        "¹ Nominal post, adhesive and gel resistance only.",
        "Nominal h = 5, gel 0.15 mm at 6 W/(m·K). Adverse h = 3, gel",
        "0.23 mm at 4 W/(m·K), reduced ceramic and bond conductivity.",
        "",
        "The model sends 9.29 W to the plate. Package, PCB, mask",
        "and contact losses are excluded. A 20 µm mask at 0.2 W/(m·K)",
        "could add 24.7 °C at U20. Junction temperatures are unknown.",
    ],
)
pdf.showPage()

page(4, "U20 contact and cooling controls")
text(36, 472, "REAR CONTACT    /    U20    /    BOARD COORDINATES", 10, blue, True)


def patch(x, y, w, h, color):
    rect(210 + (x - 178.85 - w / 2) * 54, 359 - (y - 132.85 + h / 2) * 54, w * 54, h * 54, color)


patch(178.85, 132.85, 5.0, 2.6, grey)
patch(178.85, 132.85, 4.4, 2.0, "#94D6D1")
for x, y in d["contacts"]["P_U20"]["capped"]:
    pdf.setFillColor(HexColor(orange))
    pdf.circle(210 + (x - 178.85) * 54, 359 - (y - 132.85) * 54, 8.1, fill=1, stroke=0)
text(109, 387, "4.4 × 2.0 mm ceramic tip", 12, ink, True)
text(109, 366, "±0.20 registration per axis", 10, ink)
text(109, 349, "0.10 gel spread allowance", 10, ink)
text(36, 260, "Fill, copper cap and planarize both marked vias.", 13, orange, True)
para(
    36,
    235,
    [
        "Two 0.30 mm drills at X 179.50 and 180.50, Y 133.80.",
        "Require a flat, insulated rear surface. Reject open,",
        "dimpled or tent-only holes under the interface.",
        "",
        "Each ground return runs 0.70 mm wide for 80% of",
        "its length and narrows to 0.40 mm at the package.",
        "No change to the switching node or control settings.",
    ],
)
text(451, 472, "AIRFLOW AND PROTECTION    /    OPTIONAL AIR KIT", 10, blue, True)
for y, k, lines in [
    (
        436,
        "Two temperature probes",
        [
            "Fit insulated 203AT-2 sensors on U20 and U101. Connect",
            "them to F_J2 and F_J3 respectively. Verify contact, lag and",
            "the latching trip before sustained loads.",
        ],
    ),
    (
        326,
        "Full speed on the installed fans",
        [
            "The 5 V fan outputs are fixed. Retain tach monitoring and",
            "the existing run interlock. The speed curve requires a new",
            "actuator and independent airflow verification.",
        ],
    ),
    (
        216,
        "Test the vane and soft seating strips",
        [
            "Compare delivered airflow, U20, U101, U102 and inlet",
            "temperature with and without the vane. Check cable slack,",
            "fastener preload, vibration, audio spurs and hot restart.",
            "The thermal model gives these parts no cooling credit.",
        ],
    ),
]:
    text(451, y, k, 15, ink, True)
    para(451, y - 23, lines)
pdf.showPage()
pdf.save()
