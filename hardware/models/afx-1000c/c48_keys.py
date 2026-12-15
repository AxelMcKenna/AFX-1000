"""C48B flat-backed keys and the free-standing two-switch fit trial."""

import csv
import json
from math import dist, hypot
from zipfile import ZipFile

import numpy as np
from c20_fit import M, box, clear, overlap, tray
from c46_blanks import cyl, export
from c48.fab import flashes
from c48_design import ROOT
from c48_selectors import section
from verify_c42_fit import locations

PAIR = (11.5, 24.5)
POSTS = [(x, y) for x in (4, 32) for y in (4, 22)]
PRINTS = ("keycap", "keyPlate", "keyDeck")


def key(folder, parts):
    path = folder / "keycap.stl"
    # Replace the small contact foot and overhanging flange with a flat bed face.
    # Keep the captive shoulder, exposed face and height from the original.
    assert section(path, 0.5) == [[4.2, 4.2]]
    assert section(path, 1.7) == [[11.4, 11.4]]
    assert section(path, 2.1) == [[9.0, 9.0]]
    cap = M.cylinder(0.3, 5.4, 5.7, quality=64) + cyl(0, 0, 11.4, 0.3, 1.8)
    cap += cyl(0, 0, 9, 1.7, 8.35) + M.cylinder(0.15, 4.5, 4.35, quality=64).translate((0, 0, 8.35))
    actual = export(cap, path)
    assert np.allclose(actual.bounding_box(), (-5.7, -5.7, 0, 5.7, 5.7, 8.5))
    for z, d in [(0.05, 10.9), (0.5, 11.4), (1.79, 11.4), (1.81, 9), (8.34, 9), (8.45, 8.8)]:
        assert section(path, z) == [[d, d]]
    (row,) = [r for r in parts if r["name"] == "keycap"]
    assert (int(row["installed"]), int(row["trial"])) == (29, 2)
    row["solid_g_total"] = round(actual.volume() * 29 * 0.00124, 2)


def fixture(folder, parts):
    plate = box(0, 36, 0, 26, -2, 0)
    deck = box(0, 36, 0, 26, 7.6, 10)
    for x, y in POSTS:
        plate -= cyl(x, y, 3.2, -3, 1)
        deck += cyl(x, y, 6.6, 0, 7.8)
        deck -= cyl(x, y, 2.55, -1, 6)
    for x in PAIR:
        # Match the 36-sided guide in the actual C12 lid.
        deck -= M.cylinder(4, 5, quality=36).translate((x, 13, 7))
        for side in (-1, 1):
            u = x + side * 4
            v = 13 + side * 4
            plate += box(u - 0.7, u + 0.7, 11.9, 14.1, -0.1, 1.4)
            plate += box(x - 3, x + 3, v - 0.7, v + 0.7, -0.1, 1.4)
        for v in (10.75, 15.25):
            u = x + (-4.3 if x < 18 else 4.3)
            plate -= box(u - 1, u + 1, v - 0.9, v + 0.9, -3, 0.1)
    for name, shape in [("keyPlate", plate), ("keyDeck", deck.rotate((180, 0, 0)))]:
        actual = export(shape, folder / (name + ".stl"))
        if name == "keyDeck":
            top = actual.rotate((180, 0, 0))
        else:
            bottom = actual
        size = actual.bounding_box()
        parts.append(
            dict(
                name=name,
                trial=1,
                additional=0,
                installed=0,
                x_mm=36,
                y_mm=26,
                z_mm=round(size[5] - size[2], 2),
                solid_g_total=round(actual.volume() * 0.00124, 2),
            )
        )
    clear(top, bottom, "closed jig")
    for x, y in POSTS:
        clear(cyl(x, y, 3.15, -2, 0), bottom, "clearance")
        clear(cyl(x, y, 2.5, 0, 5.9), top, "pilot")
    for x in PAIR:
        clear(box(x - 3.1, x + 3.1, 9.9, 16.1, 0, 3.7), bottom, "switch case")
        for v in [10.75, 15.25]:
            clear(box(x - 4.65, x + 4.65, v - 0.6, v + 0.6, 0, 1.3), bottom, "feet")
            clear(cyl(x + (-4.3 if x < 18 else 4.3), v, 1.5, -2, 0), bottom, "meter access")
        swept(top, x, 13)


def swept(lid, x, y):
    # Guide apothem 4.981. Bound upright translation through 0.47 radial offset
    # and the flange throughout nominal play, at all heights from full press to lift.
    clear(cyl(x, y, 9.96, 6.25, 14.95), lid, "button sweep")
    clear(cyl(x, y, 12.44, 4.45, 7.6), lid, "flange sweep")
    assert overlap(cyl(x, y, 10.1, 8, 9), lid) > 1
    assert overlap(cyl(x, y, 11.4, 7.55, 7.65), lid) > 0.9


def check(folder, parts):
    key(folder, parts)
    fixture(folder, parts)
    lids = [tray(folder / f"lid{side}.stl") for side in "LR"]
    panel = json.JSONDecoder().raw_decode((ROOT / "assembly.html").read_text().split("const boards=")[1])[0][
        2
    ]["parts"]
    keys = locations("keys")
    assert len(keys) == 29 and dist(*keys[3:5]) == PAIR[1] - PAIR[0]
    factory = folder.parents[1] / "factory-163"
    with ZipFile(factory / "panel-plots-REVIEW.zip") as z:
        paste = flashes(z.read("panel-F_Paste.gbr").decode())
    with (factory / "positions.csv").open() as f:
        pos = {row["Designator"]: row for row in csv.DictReader(f)}
    with (factory / "assembly-bom.csv").open() as f:
        (order,) = [row for row in csv.DictReader(f) if row["LCSC Part #"] == "C2837531"]
    assert order["Footprint"] == "KH_6x6_5_9mm"
    assert order["Designator"].split(",") == [f"S{i}" for i in range(1, 30)]
    nearby = []
    for i, (x, y) in enumerate(keys):
        ref = f"S{i + 1}"
        switch = panel[ref]
        assert switch["value"] == order["Comment"] == "KH-6X6X5H-STM"
        row = pos[ref]
        assert row["Layer"] == "Top" and float(row["Rotation"]) == 0
        assert np.allclose([float(row[f"Mid {a}"].removesuffix("mm")) for a in "XY"], [x - 4, 153 - y])
        pads = []
        for n, dy, net in [("1", -2.25, f"K{i:02}"), ("2", 2.25, "GND")]:
            for dx in (-4.5, 4.5):
                pads.append([n, round(x - 4 + dx, 3), round(y - 4 + dy, 3), 1, 1, net])
        assert sorted(pads) == sorted(switch["pads"]), ref
        actual = [g for tag, g in paste if tag == ref]
        assert len(actual) == 4
        for g in actual:
            x0, y0, x1, y1 = g.bounds
            assert np.allclose([x1 - x0, y1 - y0, g.area], [1, 1, 1])
        assert sorted((round(g.centroid.x, 4), round(g.centroid.y, 4)) for g in actual) == sorted(
            (a, round(149 - b, 4)) for _, a, b, *_ in pads
        )
        swept(lids[int(x > 186)], x, y)
        # Check the full pad extents of nearby top parts, including the space between pins.
        for other, part in panel.items():
            if other == ref or part["face"] != "F.Cu":
                continue

            def gap(axis, centre):
                edges = [(p[axis] + 4 - p[axis + 2] / 2, p[axis] + 4 + p[axis + 2] / 2) for p in part["pads"]]
                return max(0, min(a for a, b in edges) - centre, centre - max(b for a, b in edges))

            if hypot(gap(1, x), gap(2, y)) < 6.21:
                nearby.append((ref, other, part["value"]))
    assert nearby == [("S27", "U5", "74HC165D,653")]
    # Worst released height from the general 3–6 mm tolerance, then max stroke.
    low = 5 - 0.15 - (0.3 + 0.1)
    high = 5 + 0.15
    free_lift = 7.6 - high - 1.8
    # U5 is Nexperia SO16 SOT109-1. Add a screening allowance for solder.
    clearance = low - 1.75 - 0.2
    # Include switch lid and rivets from the Kinghelm drawing with their tolerances.
    rivet_gap = low - (3.15 + 0.15 + 0.3 + 0.1)
    assert clearance >= 2.4 and rivet_gap >= 0.7 and free_lift >= 0.6
    spacing = min(dist(k, p) for i, k in enumerate(keys) for p in keys[:i])
    # Use the circumscribed guide radius, plus allowance for the faceted cap.
    side_gap = spacing - 11.4 - 2 * 0.51
    assert side_gap > 0.5
    return dict(
        switches=len(keys),
        paste_flashes=4 * len(keys),
        closest_pitch_mm=spacing,
        flange_gap_at_opposite_offsets_mm=round(side_gap, 3),
        screened_radial_offset_mm=0.47,
        free_lift_nominal_mm=0.8,
        free_lift_tall_switch_mm=round(free_lift, 2),
        upright_rivet_gap_mm=round(rivet_gap, 2),
        upright_U5_gap_mm=round(clearance, 2),
        pressed_height_above_bare_lid_mm=round(low + 8.5 - 10, 2),
        check_under_flange="S27 over U5 pad envelope",
    )


def drawing():
    from c47_plug_card import AMBER, BLUE, GREEN, INK, PALE, sheet

    s, text, line, rect, _ = sheet("C48B • Pushbutton trial at 13 mm pitch")
    text(11, 14, "AFX–1000C     /     C48B     •     PUSHBUTTONS", 3.5, BLUE, True)
    text(199, 14, "UNPOWERED TRIAL", 3.5, AMBER, True, "end")
    text(11, 26, "Check two buttons before printing 29", 6.3, INK, True)
    text(11, 35, "Use two loose KH-6X6X5H-STM switches. Print two caps, one plate and one deck.", 3.5)
    text(11, 41, "Print the wide faces down. The posts and switch guides should point up.", 3.5)

    def circle(x, y, r, fill, stroke="none"):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width=".35"/>')

    for back, ox in enumerate([11, 109]):
        text(ox, 54, ["Plate from above", "Meter access from below"][back], 4.3, BLUE, True)

        def block(x, y, w, h, c):
            rect(ox + (x - w / 2) * 2.5, 59 + (y - h / 2) * 2.5, w * 2.5, h * 2.5, c)

        block(18, 13, 36, 26, PALE)
        for x, y in POSTS:
            circle(ox + x * 2.5, 59 + y * 2.5, 4, "white", INK)
        for x in PAIR:
            if not back:
                for sign in (-1, 1):
                    block(x + sign * 4, 13, 1.4, 2.2, BLUE)
                    block(x, 13 + sign * 4, 6, 1.4, BLUE)
                    block(x, 13 + sign * 2.25, 9, 0.7, AMBER)
                block(x, 13, 6, 6, INK)
                circle(ox + x * 2.5, 91.5, 4.375, "white")
            else:
                u = x + (-4.3 if x < 18 else 4.3)
                for v in [10.75, 15.25]:
                    block(u, v, 2, 1.8, AMBER)
                line([(ox + u * 2.5, 89), (ox + u * 2.5, 94)], AMBER, 0.55, "1 1")
                text(ox + x * 2.5, 93, "Pair", 3.2, AMBER, True, "middle")
    text(11, 131, "Feet point left and right. Blue guides", 3.2)
    text(11, 136, "locate the switch bodies.", 3.2)
    text(109, 131, "Probe the two squares on one side.", 3.2)
    text(109, 136, "Open at rest. Closed while pressed.", 3.2)
    text(11, 149, "Assembled section", 4.25, BLUE, True)
    text(136, 149, "Actual size", 4.25, BLUE, True)

    def section_box(x, y, w, h, c):
        rect(62 + 4 * (x - w / 2), 209 - 4 * (y + h), 4 * w, 4 * h, c)

    section_box(0, -2, 16, 2, PALE)
    for sign in [-1, 1]:
        section_box(sign * 6.5, 7.6, 3, 2.4, BLUE)
    section_box(0, 0, 6, 3.15, INK)
    section_box(0, 3.15, 3.5, 1.85, AMBER)
    section_box(0, 5, 11.4, 1.8, GREEN)
    section_box(0, 6.8, 9, 6.7, GREEN)
    text(62, 173, "Cap", 3.3, "white", True, "middle")
    text(62, 204, "Switch", 3.2, "white", True, "middle")
    text(62, 214, "Plate", 3.25, INK, True, "middle")
    text(62, 224, "0.8 mm nominal gap under deck", 3.35, GREEN, True, "middle")
    rect(141, 158, 36, 26, PALE, INK)
    for x, y in POSTS:
        circle(141 + x, 158 + y, 1.6, "white", INK)
    for x in PAIR:
        circle(141 + x, 171, 5, "white", BLUE)
    text(159, 192, "36 × 26 mm", 3.35, INK, True, "middle")
    text(159, 199, "13 mm between centres", 3.3, INK, False, "middle")
    text(159, 210, "Cap flange down", 3.35, GREEN, True, "middle")
    text(159, 216, "against the plunger", 3.35, GREEN, True, "middle")
    rect(11, 229, 188, 32, PALE)
    text(16, 237, "Test each button, then both together, with the intended film in place.", 3.6, GREEN, True)
    text(16, 245, "Check centre and edge presses. Both caps must return freely every time. Reject any", 3.35)
    text(16, 252, "rubbing, stuck contact or movement of the other key. Do not force the switches.", 3.35)
    text(11, 270, "Print A4 at 100%. Check the scale bar. See KEYS.md for assembly and checks.", 3.3)
    line([(11, 281), (111, 281)])
    for i in range(11):
        line([(11 + 10 * i, 281), (11 + 10 * i, 276 if i % 5 == 0 else 278)])
    text(116, 282, "100 mm", 3.5, INK, True)
    text(199, 282, "ENGINEERING HOLD", 3.35, AMBER, True, "end")
    return "\n".join(s + ["</g></svg>"]) + "\n"
