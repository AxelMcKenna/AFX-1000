"""Build a dimensioned trial sheet and physical sample comparison at true scale."""

import json

import footprint as f
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

INK = "#132737"
TEAL = "#056e6a"
MUTED = "#42576a"
LIGHT = "#eaf2f4"
GOLD = "#ad6411"
WARN = "#9c350e"
WHITE = "#ffffff"
DATA = json.loads((f.HERE / "review.json").read_text())
pdf = Canvas(str(f.HERE / "ES9292QPRO-trial.pdf"), pagesize=A4, invariant=1)
pdf.setTitle("AFX-1000 | ES9292QPRO trial land pattern and S06 pin map")
pdf.setAuthor("AFX-1000")
pdf.setViewerPreference("PrintScaling", "None")


def label(x, y, s, size=10, color=INK, bold=False, align="left"):
    pdf.setFillColor(HexColor(color))
    pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    method = dict(left=pdf.drawString, right=pdf.drawRightString, center=pdf.drawCentredString)[align]
    method(x * mm, (297 - y) * mm, str(s))


def rect(x, y, w, h, color):
    pdf.setFillColor(HexColor(color))
    pdf.rect(x * mm, (297 - y - h) * mm, w * mm, h * mm, stroke=0, fill=1)


def header(n, title, sub):
    label(14, 14, "AFX-1000    /    S06     +     A_U201", 10, TEAL, True)
    label(196, 14, f"ES9292QPRO     /     0{n}    OF    02", 9, MUTED, True, "right")
    label(14, 28, title, 22, INK, True)
    label(14, 36, sub, 10, MUTED)
    rect(14, 42, 182, 11, "#fcf0e8")
    label(
        18,
        49,
        "TRIAL ONLY    /    ES9291Q package assumptions. Do not fabricate from this drawing.",
        10,
        WARN,
        True,
    )
    rect(14, 279, 182, 0.3, TEAL)
    label(14, 286, "ESS ES9292PRO v0.1, pp. 12-15, 179, 183     /     ES9291 v0.3.1, p. 173", 8, MUTED)
    label(196, 286, "UNVERIFIED    /    mm", 8, WARN, True, "right")


def drawing(cx, cy, scale, mirror=False):
    pdf.saveState()
    pdf.translate(cx * mm, (297 - cy) * mm)
    pdf.scale((-1 if mirror else 1) * mm * scale, -mm * scale)
    pdf.setStrokeColor(HexColor(MUTED))
    pdf.setLineWidth(0.035)
    pdf.rect(-3.5, -3.5, 7, 7)
    for n, x, y, w, h in f.pads():
        pdf.setFillColor(HexColor(TEAL if n == 49 else GOLD if n == 1 else INK))
        if n == 49:
            pdf.rect(x - w / 2, y - h / 2, w, h, stroke=0, fill=1)
        else:
            pdf.roundRect(x - w / 2, y - h / 2, w, h, 0.05, stroke=0, fill=1)
    pdf.setFillColor(HexColor(GOLD))
    pdf.circle(-3.65, -3.65, 0.19, fill=1, stroke=0)
    if scale > 1:
        pdf.setFillColor(HexColor("#bceae1"))
        for x, y in f.windows():
            pdf.rect(x - f.WINDOW / 2, y - f.WINDOW / 2, f.WINDOW, f.WINDOW, fill=1, stroke=0)
        pdf.setFillColor(HexColor(WHITE))
        for x, y in f.via_sites():
            pdf.circle(x, y, f.DRILL / 2, stroke=0, fill=1)
    pdf.restoreState()
    if scale > 1:
        for n, x, y, w, h in list(f.pads())[:48]:
            if w > h:
                x *= 4.22 / abs(x)
            else:
                y *= 4.22 / abs(y)
            label(cx + x * scale, cy + y * scale + 1, n, 7, GOLD if n == 1 else MUTED, True, "center")


header(1, "Codec land pattern", "Front copper at 0 degrees. The pin numbers follow the ES9292QPRO top view.")
drawing(62, 110, 10)
label(62, 163, "10 : 1    /    Pin 1 in amber", 9, TEAL, True, "center")
for i, (title, detail) in enumerate(
    [
        ("48 terminals  +  pad 49", "7 x 7 body, pin 49 to ground"),
        ("0.50 pitch  /  5.30 square pad", "Assumed from the ES9291Q"),
        ("0.25 x 0.82 copper lands", "0.25 gap between adjacent pins"),
        ("16 paste windows, 1 x 1 each", "57.0% nominal coverage on pad 49"),
        ("9 proposed via sites", "0.30 drills at 1.36 spacing, in white"),
        ("4.20 courtyard half-width", "8.40 square inside the reservation"),
    ]
):
    label(118, 68 + i * 17, title, 10, INK, True)
    label(118, 74 + i * 17, detail, 9, MUTED)
rect(14, 173, 182, 58, LIGHT)
label(19, 182, "Sample check    /    1 : 1", 12, INK, True)
label(19, 189, "Print on A4 at actual size. Measure both reference bars before comparing a sample.", 9, MUTED)
drawing(35, 205, 1)
drawing(77, 205, 1, True)
label(35, 218, "PCB top", 9, INK, True, "center")
label(77, 218, "Chip underside", 9, INK, True, "center")
label(35, 224, "Mounting view", 8, MUTED, False, "center")
label(77, 224, "Mirrored left to right", 8, MUTED, False, "center")
rect(112, 204.85, 50, 0.3, INK)
for x in (112, 162):
    rect(x - 0.1, 203, 0.2, 4, INK)
rect(181.85, 195, 0.3, 20, INK)
for y in (195, 215):
    rect(180, y - 0.1, 4, 0.2, INK)
label(137, 213, "50 mm", 9, INK, True, "center")
label(182, 223, "20 mm", 9, INK, True, "center")
label(14, 243, "What a sample can establish", 13, INK, True)
for i, t in enumerate(
    [
        "Check the pin 1 corner and row alignment. Measure the span of 11 pitch intervals under magnification.",
        "The trial predicts 5.50 mm between the first and last terminal centers on each edge.",
        "Paper cannot establish tolerances, pad wetting or stencil release. Obtain the exact package drawing",
        "and confirm the assembly process before placing the part. No via holes are in the library footprint.",
    ]
):
    label(14, 251 + i * 6, t, 9.5, MUTED)
pdf.showPage()
header(
    2,
    "Signal board pin map",
    "S06 schematic export    /    41 assigned pins    /    8 intentionally open    /    no codec routing",
)
for x, start, end in [(14, 1, 25), (107, 26, 49)]:
    for off, k in [(2, "PIN"), (11, "FUNCTION"), (46, "S06 NET")]:
        label(x + off, 63, k, 8, TEAL, True)
    for i, n in enumerate(range(start, end + 1)):
        y = 70 + i * 6.45
        if i % 2 == 0:
            rect(x, y - 4.5, 89, 6.45, LIGHT)
        pin, net = DATA["schematic_pins"][str(n)]
        label(x + 2, y, n, 8, TEAL, True)
        label(x + 11, y, pin.rsplit("_", 1)[0], 7.4, INK, True)
        label(x + 46, y, net or "NC", 7.6, MUTED if net else GOLD)
label(14, 238, "Placement comparison at X 92, Y 72 mm", 12, INK, True)
label(
    14,
    245,
    "Straight-line distance to the matching resistor pad, measured in the board plane. No routing is implied.",
    9,
    MUTED,
)
for i, (angle, distances) in enumerate(
    DATA["s06_overlay"]["source_resistor_distances_mm_by_kicad_angle"].items()
):
    x = 14 + 46 * i
    label(x, 254, angle + " degrees", 9, TEAL, True)
    for j, (r, v) in enumerate(distances.items()):
        label(x, 260 + j * 5, r + "    " + format(v, ".2f") + " mm", 8.5, INK)
pdf.save()
