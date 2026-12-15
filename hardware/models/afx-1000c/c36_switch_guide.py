"""Regenerate the A4 assembly drawing from the exported slider meshes."""

from html import escape

from c36_switch import KIT, box, solids

frame, paddle, back, gauge, coupon = solids(KIT)
ink = "#142c40"
grey = "#425c73"
teal = "#006f72"
s = [
    """<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 1414 1000"><title>AFX-1000C • Rear RUN slider, unpowered trial</title><rect width="1414" height="1000" fill="white"/><g font-family="DejaVu Sans,sans-serif">"""
]


def label(x, y, a, size=18, color=ink, bold=0, anchor="start"):
    s.append(
        f'<text x="{x}" y="{y}" font-weight="{700 if bold else 400}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(a)}</text>'
    )


def rect(x, y, w, h, c):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')


def line(x, y, X, Y, col=grey):
    s.append(f'<path d="M{x},{y} L{X},{Y}" fill="none" stroke="{col}" stroke-width="2"/>')


def poly(a, colour, stroke="none", width=0):
    path = " ".join("M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in p) + "Z" for p in a)
    s.append(
        f'<path d="{path}" fill="{colour}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>'
    )


def draw(m, x, y, k, col, shade, top=False):
    if not top:
        m = m.rotate((90, 0, 0))
    # Draw the orthogonal extrusions in depth order from the actual mesh.
    levels = sorted(set(round(float(v[2]), 4) for v in m.to_mesh().vert_properties))
    for a, b in zip(levels, levels[1:]):
        shapes = m.slice((a + b) / 2).to_polygons()

        def plane(z):
            return [
                [(x + k * (u - 0.48 * z), y + k * (v + 0.47 * z)) for u, v in points] for points in shapes
            ]

        for p, q in zip(plane(a), plane(b)):
            for i in range(len(p)):
                poly([[p[i - 1], p[i], q[i], q[i - 1]]], shade, shade, 0.55)
        poly(plane(b), col, ink, 1.1)


rect(0, 0, 1414, 124, ink)
label(48, 40, "AFX-1000C    /    C36     +     MECHANICAL FIT TRIAL", 17, "#8edbd0", 1)
label(46, 94, "Rear RUN slider", 44, "white", 1)
label(1364, 73, "UNPOWERED ONLY     /     1 OF 1", 18, "white", 1, "end")
for x, num, title in [(48, "01", "Frame"), (506, "02", "Paddle"), (958, "03", "Keeper")]:
    label(x, 176, num, 22, teal, 1)
    label(x + 52, 176, title, 26, ink, 1)
draw(frame, 246, 315, 14, "#4e7893", "#1a3e5a")
draw(paddle, 702, 312, 22, "#f8ae42", "#cd6b11")
draw(back, 1178, 311, 16, "#91bbcf", "#487894")
for x, words in [
    (48, ["Set the outside face down.", "Keep both top keys together."]),
    (506, ["Thumb through the narrow slot.", "Leave the fork pointing up."]),
    (958, ["Match two notches above, one below.", "Check free travel before bonding."]),
]:
    for i, w in enumerate(words):
        label(x, 474 + 27 * i, w, 19, grey)
rect(46, 532, 1322, 2, "#cedeeb")
label(48, 581, "04", 22, teal, 1)
label(100, 581, "Dry fit on the coupon", 26, ink, 1)
label(768, 581, "05", 22, teal, 1)
label(820, 581, "Engage the switch", 26, ink, 1)
# Actual section normal to Z at switch centre. Outside of the case at top.
for x0, side in [(917, -1), (1220, 1)]:

    def section(m, c):
        poly(
            [[(x0 + u * 11, 726 + v * 11) for u, v in points] for points in m.slice(0.4).to_polygons()],
            c,
            ink,
            1.25,
        )

    for a, b in [(-12, -9), (9, 12)]:
        section(box(a, b, 0, 2.4, -4, 4), "#d7e2e9")
    section(frame, "#4e7893")
    section(back, "#91bbcf")
    section(paddle.translate((1.25 * side, 0, 0)), "#f8ae42")
    section(box(-4.5, 4.5, 4.05, 8.05, -2.2, 1.3), "#374c60")
    section(box(side - 0.75, side + 0.75, 2.05, 4.05, -0.45, 1.05), "#17bbb0")
    label(x0, 848, ("Left" if side < 0 else "Right") + " detent", 17, grey, 1, "middle")
label(1070, 629, "OUTSIDE    /    TOP VIEW", 15, teal, 1, "middle")


# Gauge in top view with switch location.
def plan(m, z, c):
    poly([[(576 + u * 8.6, 710 + v * 8.6) for u, v in p] for p in m.slice(z).to_polygons()], c, ink, 1.2)


plan(coupon, -8, "#f1f5f8")
plan(coupon, 0, "#bacbd8")
plan(coupon, -5, "#bacbd8")
plan(gauge, -3, "#73c2b7")
plan(frame, 0.4, "#4e7893")
plan(back, 0.4, "#91bbcf")
plan(paddle, 0.4, "#f8ae42")
line(82, 663, 126, 663)
line(126, 663, 168, 754)
label(83, 648, "M3 × 6", 17, ink, 1)
label(604, 644, "Fork", 17, ink, 1)
line(630, 656, 586, 724)
label(104, 858, "Gauge feet down    /    Six switch holes at right", 18, grey, 1)
label(
    48,
    910,
    "Unplug all sources. Fit the board first, then seat the slider from outside. Test both detents by continuity.",
    19,
    ink,
)
rect(0, 936, 1414, 64, ink)
label(
    48,
    976,
    "SERVICE    /    Pull the slider assembly straight out before lifting the board. SW1 leaves circuitry live.",
    20,
    "white",
    1,
)
s.append("</g></svg>")
(KIT / "guide.svg").write_text("".join(s) + "\n")
