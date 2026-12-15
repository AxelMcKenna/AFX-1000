"""C48B loose slide-switch trial using the actual panel plots and printed cap geometry."""

import json
from zipfile import ZipFile

import numpy as np
import trimesh
from c20_fit import box, clear, mesh, overlap, tray
from c46_blanks import cyl, export
from c48.fab import holes
from c48_design import ROOT
from verify_c42_fit import locations

# Viewed from the actuator side. All dimensions in mm from the nominal switch centre.
SINGLE = [(-2, 0), (0, 0), (2, 0)]
PINS = {
    "S30": (SINGLE, ["K29", "GND", None]),
    "S31": (SINGLE, ["D25", "GND", None]),
    "S32": (
        [(x, y) for y in (1.7, -1.7) for x in (-2.5, 0, 2.5)],
        [None, "MANUAL_N", "+3V3", "D0", "GND", None],
    ),
    "S33": ([(-4, 0), (0, 0), (2, 0), (4, 0)], ["K30", "GND", None, "K31"]),
}
POSTS = [(x, y) for y in (8.5, 47.5) for x in (272.5, 327.5)]


def layout(folder):
    source = (ROOT / "assembly.html").read_text().split("const boards=")[1]
    parts = json.JSONDecoder().raw_decode(source)[0][2]["parts"]
    with ZipFile(folder.parents[1] / "factory-163/panel-plots-REVIEW.zip") as z:
        pth = holes(z.read("panel-PTH.drl").decode())
        npth = holes(z.read("panel-NPTH.drl").decode(), False)
    drills = {(round(g.centroid.x + 4, 4), round(153 - g.centroid.y, 4)): r * 2 for _, g, r in pth}
    slots = {
        (round(g.centroid.x + 4, 4), round(153 - g.centroid.y, 4)): (round(g.length + 2 * r, 4), 2 * r)
        for _, g, r in npth
        if g.geom_type == "LineString"
    }
    assert len(slots) == 6
    assert [(x, y) for x, y, *_ in locations("slides")] == [(281, 15), (301, 15), (321, 15), (313, 42)]
    for (ref, (offsets, nets)), (x, y, *_), opening in zip(
        PINS.items(), locations("slides"), locations("slots"), strict=True
    ):
        part = parts[ref]
        assert part["face"] == "F.Cu" and len(part["pads"]) == len(nets)
        for n, ((dx, dy), net) in enumerate(zip(offsets, nets, strict=True), 1):
            (pad,) = [p for p in part["pads"] if p[0] == str(n)]
            assert np.allclose([pad[1] + 4, pad[2] + 4], [x + dx, y + dy])
            assert pad[-1] == (net or f"unconnected-({ref}-Pad{n})")
            assert drills[x + dx, y + dy] == 0.95
        span = {"S30": 8.3, "S31": 8.3, "S32": 0, "S33": 12.4}[ref]
        if span:
            for side in [-1, 1]:
                assert slots.pop((x + side * span / 2, y)) == (2.0, 1.1)
        yield ref, x, y, opening, span
    assert not slots


def section(path, z):
    data = trimesh.load_mesh(path).section([0, 0, 1], [0, 0, z])
    return sorted([[round(float(v), 3) for v in np.ptp(loop[:, :2], axis=0)] for loop in data.discrete])


def check(folder, parts):
    # Work in case XY, with z=0 at the top surface of the dummy PCB.
    lid = tray(folder / "lidR.stl")
    base = box(268, 332, 4, 52, -1.6, 0)
    deck = box(268, 332, 4, 52, 7.6, 10)
    notch = box(288, 293, 3, 6.5, -2, 11)
    base -= notch
    deck -= notch
    for x, y in POSTS:
        deck += cyl(x, y, 6.6, 0, 7.8)
        deck -= cyl(x, y, 2.55, -0.1, 6)
        base -= cyl(x, y, 3.2, -2, 1)
    swept = []
    result = {}
    for ref, x, y, (sx, sy), span in layout(folder):
        dry = ref == "S32"
        capfile = folder / ("dry.stl" if dry else "slide.stl")
        cap = mesh(capfile)
        tip, pocket, stem, flange, body, fin_height = (
            (1.5, 1.8, (3.65, 3.6), 3.35, 3.5, 2) if dry else (2, 2.32, (4, 3.9), 1.9, 4.7, 4)
        )
        assert section(capfile, 1) == [[pocket, pocket], [5.5, 6.0]]
        assert section(capfile, 5) == [list(stem)]
        limit = 2 if ref == "S33" else 1
        play = (pocket - tip) / 2
        margin = [(sx - stem[0]) / 2 - limit - play, (sy - stem[1]) / 2 - play]
        lift = 7.6 - flange - body
        assert min(margin) >= 0.139 and 0 < lift < fin_height

        # Bound every cap position from the body to the underside of the lid,
        # across full stroke and the whole nominal fin/pocket clearance.
        def block(w, d, z0, z1, x=x, y=y):
            return box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z1)

        width = {"S30": 8.7, "S31": 8.7, "S32": 9.1, "S33": 12.8}[ref]
        clear(block(width, 3.5 if dry else 4.4, 0, body), deck, ref)
        deck -= block(sx, sy, 7, 11)
        for dx, dy in PINS[ref][0]:
            base -= cyl(x + dx, y + dy, 1.3, -2, 1)
        if span:
            for sign in (-1, 1):
                base -= block(1.5, 2.4, -2, 1, x + sign * span / 2, y)
        travel = limit + play
        h = cap.bounding_box()[5]
        envelope = block(5.5 + 2 * travel, 6 + 2 * play, body, 7.6 - 0.0001)
        envelope += block(stem[0] + 2 * travel, stem[1] + 2 * play, body, body + lift + h)
        clear(envelope, lid, ref)
        clear(envelope, deck, ref)
        for other in swept:
            clear(envelope, other, ref)
        swept.append(envelope)
        fin = box(-tip / 2, tip / 2, -tip / 2, tip / 2, 0, fin_height)
        clear(cap, fin, ref)
        assert overlap(cap, fin.translate((play + 0.05, 0, 0))) > 0.01
        # Probe the actual opening on all four sides at mid roof height.
        for dx, dy in [(sx / 2, 0), (-sx / 2, 0), (0, sy / 2), (0, -sy / 2)]:
            for scale, inside in [(0.99, True), (1.01, False)]:
                sample = block(0.025, 0.025, 8, 9, x + dx * scale, y + dy * scale)
                assert (overlap(sample, lid) < 0.0001) == inside
        result[ref] = dict(
            stroke_mm=2 * limit,
            fin_play_each_mm=round(play, 3),
            free_lift_mm=round(lift, 3),
            engagement_at_max_lift_mm=round(fin_height - lift, 3),
            remaining_xy_mm=[round(v, 3) for v in margin],
        )
    for name, model in [("switchPlate", base), ("switchDeck", deck.rotate((180, 0, 0)))]:
        actual = export(model, folder / (name + ".stl"))
        if name == "switchDeck":
            actual = actual.rotate((180, 0, 0))
            for env in swept:
                clear(env, actual, name)
            clear(base, actual, name)
        bounds = actual.bounding_box()
        sizes = [round(b - a, 2) for a, b in zip(bounds[:3], bounds[3:], strict=True)]
        parts.append(
            dict(
                name=name,
                trial=1,
                additional=0,
                installed=0,
                x_mm=sizes[0],
                y_mm=sizes[1],
                z_mm=sizes[2],
                solid_g_total=round(actual.volume() * 0.00124, 2),
            )
        )
    for p in parts:
        if p["name"] in ("slide", "dry"):
            p["trial"], p["additional"] = p["additional"], 0
    return result


def drawing(folder):
    from c47_plug_card import AMBER, BLUE, GREEN, INK, PALE, sheet

    positions = list(layout(folder))
    s, text, line, rect, _ = sheet("C48B • Four loose selector switches")
    text(11, 14, "AFX–1000C    /    C48B     •     SELECTOR TRIAL", 3.5, BLUE, True)
    text(199, 14, "NO POWER", 3.5, AMBER, True, "end")
    text(11, 26, "Test all four switches before soldering", 6.4, INK, True)
    text(11, 34, "Keep the notch at the back. Set each position from above, then turn the fixture over", 3.45)
    text(
        11, 40, "left to right and check the pins underneath. Arrows and labels refer to the top view.", 3.45
    )

    def dot(x, y, r, fill="white", edge=INK):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{edge}" stroke-width=".26"/>')

    for top in (True, False):
        x0, y0 = (12 if top else 134), 54

        def x(v, x0=x0, top=top):
            return x0 + (v - 268 if top else 332 - v)

        text(x0 + 32, 50, "ACTUATOR SIDE" if top else "PIN SIDE", 3.5, GREEN, True, "middle")
        outline = [
            (268, 4),
            (288, 4),
            (288, 6.5),
            (293, 6.5),
            (293, 4),
            (332, 4),
            (332, 52),
            (268, 52),
            (268, 4),
        ]
        line([(x(px), y0 + py - 4) for px, py in outline])
        for px, py in POSTS:
            dot(x(px), y0 + py - 4, 1.6, PALE)
        for ref, cx, cy, (w, d), span in positions:
            a, b = x(cx), y0 + cy - 4
            if top:
                rect(a - w / 2, b - d / 2, w, d, PALE, BLUE)
                text(a, b + 7, ref, 2.8, BLUE, True, "middle")
            else:
                for i, (dx, dy) in enumerate(PINS[ref][0]):
                    dot(x(cx + dx), b + dy, 0.65, AMBER if i == 0 else "white")
                if span:
                    for sign in [-1, 1]:
                        rect(x(cx + sign * span / 2) - 0.75, b - 1.2, 1.5, 2.4, PALE, INK)
                text(a, b + 7, ref, 2.8, BLUE, True, "middle")
    text(105, 66, "Flip left to right", 3.4, INK, True, "middle")
    line([(87, 73), (123, 73), (120, 71)], GREEN, 0.6)
    line([(123, 73), (120, 75)], GREEN, 0.6)
    dot(92, 83, 1.35, AMBER)
    text(96, 84, "Pin 1", 3.35, INK, True)
    text(105, 94, "64 × 48 mm", 3.4, INK, True, "middle")
    text(11, 112, "Pin side enlarged    /    Test loose switches with a continuity meter", 4.1, BLUE, True)
    for i, ref in enumerate(["S30", "S32", "S33"]):
        cx = 41 + 64 * i
        rect(cx - 30, 117, 60, 36, PALE)
        text(cx, 124, ["S30 and S31", "S32  •  DRY", "S33  •  RELEASE"][i], 3.45, INK, True, "middle")
        for n, (dx, dy) in enumerate(PINS[ref][0], 1):
            px, py = cx - dx * (5.5 if ref == "S33" else 6), 138 + dy * 4.5
            dot(px, py, 3.4, AMBER if n == 1 else INK)
            text(px, py + 1.2, n, 3.4, "white", True, "middle")
    text(11, 162, "Closed pairs at each detent", 4.4, GREEN, True)
    text(199, 162, "Every other pair must be open.", 3.3, INK, False, "end")
    for i, row in enumerate(
        [
            ("Switch", "Left", "Centre", "Right"),
            ("S30", "USER   1–2", "—", "DEF   2–3"),
            ("S31", "SEND   1–2", "—", "MAIN   2–3"),
            ("S32", "DRY   1–2 and 4–5", "—", "FX   2–3 and 5–6"),
            ("S33", "SPIN   1–2", "ECHO   2–3", "VINYL   2–4"),
        ]
    ):
        y = 172 + i * 9
        if i % 2 == 0:
            rect(11, y - 5.5, 188, 9, PALE)
        for j, val in enumerate(row):
            text([14, 46, 107, 152][j], y, val, 3.35, BLUE if i == 0 else INK, i == 0 or j == 0)
    text(
        11,
        220,
        "S32 poles must stay isolated. On S33 the large pin gap is on the right in the pin view.",
        3.35,
        AMBER,
        True,
    )
    text(
        11,
        230,
        "Print switchDeck flat with posts up, switchPlate flat, three slide caps and one taller dry",
        3.4,
    )
    text(11, 236, "cap for S32. Seat each switch square on the plate. Fit the caps and lower the deck", 3.4)
    text(11, 242, "without force. Check all four posts seat before using four M3 × 6 screws. Do not use", 3.4)
    text(11, 248, "screws to close a gap. Stop on scraping, missed detents, lift or unexpected contact.", 3.4)
    text(
        11,
        259,
        "The printed holes are oversize. This trial cannot qualify PCB hole or slot fit.",
        3.45,
        INK,
        True,
    )
    text(11, 268, "Print A4 at 100%. Check the scale bar. See c48/SELECTORS.md before use.", 3.35)
    line([(11, 281), (111, 281)])
    for i in range(11):
        line([(11 + i * 10, 281), (11 + i * 10, 276 if i % 5 == 0 else 278)])
    text(116, 282, "100 mm", 3.5, INK, True)
    text(199, 282, "ENGINEERING HOLD", 3.3, AMBER, True, "end")
    return "\n".join(s + ["</g></svg>"]) + "\n"
