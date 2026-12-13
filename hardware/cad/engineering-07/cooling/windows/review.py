"""T3 review drawing in absolute board coordinates. This is not production CAM."""

import json

from board import HERE, WINDOWS
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def read(p):
    return json.loads(p.read_text())


contacts = read(HERE.parent / "layout.json")["contacts"]
model = read(HERE / "model.json")["contacts"]
audit = read(HERE / "audit.json")["openings"]
for face in ("Regular", "Bold"):
    pdfmetrics.registerFont(
        TTFont(face, "/usr/share/fonts/truetype/liberation/LiberationSans-" + face + ".ttf")
    )
p = Canvas(str(HERE / "review.pdf"), pagesize=(900, 600), invariant=True)
p.setTitle("AFX-1000   /   P06-T3   /   Thermal windows")
ink = "#173449"
teal = "#006C70"
muted = "#435D6C"
orange = "#AA3E1C"


def text(x, y, s, size=11, color=ink, b=False):
    face = "Bold" if b else "Regular"
    assert x + pdfmetrics.stringWidth(s, face, size) < 888, s
    p.setFillColor(HexColor(color))
    p.setFont(face, size)
    p.drawString(x, y, s)


def rect(x, y, w, h, fill):
    p.setFillColor(HexColor(fill))
    p.rect(x, y, w, h, stroke=0, fill=1)


def page(n, title):
    text(36, 561, "AFX-1000     /     P06-T3     /     ENGINEERING TRIAL", 10, teal, True)
    text(706, 561, "SOLDER MASK     /     0" + str(n), 10, muted, True)
    text(35, 512, title, 27, ink, True)
    rect(36, 43, 828, 1, "#DFE8EA")
    text(
        36,
        22,
        "FABRICATION HOLD     /     Verify with the board shop and assembler. Test electrical isolation and thermal performance before release.",
        10,
        orange,
        True,
    )


page(1, "Two openings in the rear solder mask")
text(
    36,
    481,
    "Board datum in millimetres. Viewed through the board from the front, with +Y down. Both openings expose PWR_AGND only.",
    12,
    muted,
)
for i, (ref, (a, b, c, d)) in enumerate(WINDOWS.items()):
    x0 = 36 + i * 420
    x, y = contacts[ref]["center"]
    w, h = contacts[ref]["size"]
    scale = 287 / w
    mx = x0 + 201
    my = 324
    text(x0, 442, ref + "    /    " + f"{c - a:.2f} × {d - b:.2f} mm", 15, ink, True)
    rect(x0, 211, 405, 213, "#DCF0ED")
    rect(mx + (a - x) * scale, my + (y - d) * scale, (c - a) * scale, (d - b) * scale, "#EAB265")
    p.setLineWidth(1.4)
    p.setStrokeColor(HexColor(ink))
    p.setDash([5, 3])
    p.rect(mx - w * scale / 2, my - h * scale / 2, w * scale, h * scale, stroke=1, fill=0)
    p.setDash([])
    for u, v in contacts[ref].get("capped", []):
        p.setFillColor(HexColor(orange))
        p.circle(mx + (u - x) * scale, my + (y - v) * scale, 0.15 * scale, stroke=0, fill=1)
    text(mx - 65, my + 8, "Paste-free ground", 14, ink, True)
    text(mx - 65, my - 11, f"X {a:.2f} to {c:.2f}", 11)
    text(mx - 65, my - 27, f"Y {b:.2f} to {d:.2f}", 11)
    o = audit[ref]
    text(
        x0,
        188,
        f"Nearest drill edge    {o['nominal_bore_clearance_after_mask_error_mm']:.3f} mm     /     Ground margin    {o['ground_edge_margin_mm']:.3f} mm",
        11,
        teal,
        True,
    )
    text(
        x0,
        169,
        f"Mask web    {o['mask_web_mm']:.2f} mm     /     Separation from paste    {o['paste_clearance_mm']:.2f} mm",
        11,
        muted,
    )
text(
    36,
    133,
    "Dashed lines show the ceramic tip. Orange circles mark two 0.30 mm via bores that still require fill, planarization, copper caps and mask.",
    11,
)
text(
    36,
    111,
    "Distances allow 0.075 mm per mask or paste edge. Verify actual drill position, cap extent, finished copper and mask registration separately.",
    11,
)
text(
    36,
    89,
    "Use a flat, corrosion-resistant finish and electrically insulating gel. Keep the ceramic barrier. No paste, bare metal post or conductive adhesive.",
    11,
)
p.showPage()
page(2, "Modeled copper temperature at the contact")
text(
    36,
    478,
    "Both trials use the same heat allocation, cold plate, posts and 40 °C ambient. The T3 model fills the 20 µm recess with dielectric gel.",
    12,
    muted,
)
for x, label in zip(
    [36, 143, 268, 420, 582, 749],
    ["Site", "Case", "T2 masked", "T3 aligned", "T3 highest sample", "Aligned drop"],
):
    text(x, 434, label, 11, teal, True)
i = 0
for ref in WINDOWS:
    for case, r in model[ref].items():
        y = 399 - 36 * i
        if i % 2 == 0:
            rect(34, y - 10, 830, 33, "#EFF6F6")
        t = r["samples"][0]["copper_C"]
        for x, v in zip(
            [36, 143, 268, 420, 582, 749],
            [ref, case.capitalize(), r["masked_C"], t, r["max_sample_C"], r["masked_C"] - t],
        ):
            text(
                x,
                y,
                v if isinstance(v, str) else f"{v:.1f} °C",
                13,
                teal if x == 749 else ink,
                x in (36, 749),
            )
        i += 1
text(36, 246, "How to read the comparison", 16, ink, True)
for i, s in enumerate(
    [
        "Nominal assumes h = 5 W/(m²·K) and 0.15 mm gel over the mask. Adverse assumes h = 3, 0.21 mm gel and lower material conductivities.",
        "The highest sample includes centre and four relative offsets of ±0.275 mm per axis. These samples do not establish a guaranteed limit.",
        "The model assumes a uniform copper temperature, full gel coverage and zero additional contact resistance. It cannot predict junction temperature.",
        "The T2 report shows the gel surface. This comparison includes the mask or recess and reports the copper surface for both trials.",
        "",
        "Inspect the finished openings, via caps, gel coverage and insulation. Measure U20, U101, U102 and U11 at the same input power and airflow.",
        "U102 and U11 retain full mask because the contact areas cross sensitive traces. Their temperatures could limit the finished assembly.",
    ]
):
    text(36, 218 - 20 * i, s, 11, muted)
p.showPage()
p.save()
