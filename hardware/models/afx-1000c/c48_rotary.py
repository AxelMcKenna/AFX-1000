"""C48B indexed rotary caps. Working coordinates are shaft-centred with +Y at twelve o'clock."""

import json
from math import cos, dist, radians, sin
from zipfile import ZipFile

import manifold3d as m
import numpy as np
from c20_fit import box, clear, mesh, overlap, tray
from c46_blanks import cyl, export
from c48.fab import holes
from c48_design import ROOT
from verify_c42_fit import locations


def tongue(tip=2.85):
    # Across the D, the shaft measures 4.50. Press its round side towards the flat datum.
    xz = [
        (3.38, 0.4),
        (5.1, 0.4),
        (5.1, 11.2),
        (5.7, 12),
        (5.7, 12.3),
        (3.30, 12.3),
        (3.30, 2.45),
        (tip, 1.9),
        (tip, 1.4),
    ]
    # Extrusion is centred on the shaft. Round lead-in at the mouth is approximated by a slope.
    return m.CrossSection([np.array(xz, dtype=float)]).extrude(3.8).rotate((90, 0, 0)).translate((0, 1.9, 0))


def shaft():
    bottom = cyl(0, 0, 6, -1, 2)
    return bottom + (cyl(0, 0, 6, 1.99, 9) ^ box(-1.5, 4, -4, 4, 1.99, 10))


def rotary(old, filename, big):
    r = 14 if big else 9
    assert abs(old.bounding_box()[3] - r - 0.8) < 0.001
    # The inherited flat faces -Y. Keep the ribbed grip and index. Fill the old bore.
    assert overlap(old, box(-1, -0.5, -2.9, -2.2, 6, 9)) > 0.99
    assert overlap(old, box(-2.9, -2.2, -1, -0.5, 6, 9)) < 0.001
    body = old + cyl(0, 0, 7, 0, 12.6)
    # Nominal mounting plane to tip is 20 mm. Lid consumes 10, skirt floats 1 above it.
    body -= cyl(0, 0, 6.6, -0.1, 3.2)
    body -= cyl(0, 0, 6.4, 3, 9) ^ box(-1.5, 5, -5, 5, 2, 10)
    body -= box(0, 6.4, -2.8, 2.8, -0.1, 12)
    post = shaft()
    clear(body, post, "D shoulder")
    assert overlap(body, post.rotate((0, 0, 90))) > 5
    assert overlap(body, post.translate((0, 0, 0.1))) > 0.7
    assert overlap(body, post.translate((0, 0, -0.1))) < 0.001
    tab = tongue()
    assert 0.05 < overlap(tab, post) < 0.6
    # A displaced tip clears the shaft. This is a fit check, not a force measurement.
    clear(tongue(3.02), post, "relieved spring")
    cap = body + tab
    # export() mirrors Y for case parts. Reflect Z too so the print is rotated, not handed.
    print_part = export(cap.mirror((0, 0, 1)), filename)
    # Recover the installed orientation from the actual STL.
    lo = print_part.bounding_box()
    installed = mesh(filename).translate((lo[0], lo[1], lo[2])).rotate((180, 0, 0))
    assert abs(installed.volume() - cap.volume()) < 0.1
    assert overlap(installed, body) > body.volume() - 0.1
    clear(installed, box(-0.5, 0.5, 3.2, r - 1, 13.1, 14.1), "index at twelve")
    assert overlap(installed, box(-2.8, -2.2, -0.5, 0.5, 4, 8)) > 2
    assert overlap(installed, box(-0.5, 0.5, -2.8, -2.2, 4, 8)) < 0.001
    return installed


def beam(length=10.1):
    """Straight prismatic beam sensitivity, SI-derived units of mm, N, MPa."""
    b, t = 3.8, 1.8
    inertia = b * t**3 / 12
    rows = []
    for error in [-0.2, -0.15, -0.10, 0, 0.10, 0.20]:
        delta = max(0.0, 0.15 + error)
        # Fixed-free end load. Use the near-root edge of the contact band for the arm.
        force = [3 * e * inertia * delta / length**3 for e in (1500, 3000)]
        strain = 1.5 * delta * t / length**2
        rows.append(
            dict(
                net_error_mm=error,
                deflection_mm=round(delta, 3),
                transverse_N_1p5GPa=round(force[0], 3),
                transverse_N_3GPa=round(force[1], 3),
                surface_strain_pct=round(100 * strain, 3),
            )
        )
    return rows


def check(folder, parts, save):
    panels = json.JSONDecoder().raw_decode((ROOT / "assembly.html").read_text().split("const boards=")[1])[0]
    panel = panels[2]["parts"]
    with ZipFile(folder.parents[1] / "factory-163/panel-plots-REVIEW.zip") as z:
        drills = holes(z.read("panel-PTH.drl").decode())
    points = {(round(g.centroid.x + 4, 4), round(153 - g.centroid.y, 4)): g for _, g, r in drills if r == 0.5}
    slots = {(round(g.centroid.x + 4, 4), round(153 - g.centroid.y, 4)): g for _, g, r in drills if r == 0.9}
    assert len(slots) == 20
    radii = []
    for big, name in enumerate(("knob", "dial")):
        filename = folder / (name + ".stl")
        cap = rotary(mesh(filename), filename, big)
        src = ROOT / "rotary" / filename.name
        if save:
            src.parent.mkdir(exist_ok=True)
            src.write_bytes(filename.read_bytes())
        assert src.read_bytes() == filename.read_bytes()
        (row,) = [p for p in parts if p["name"] == name]
        qty = int(row["installed"])
        row.update(trial=1, additional=qty - 1, solid_g_total=round(qty * cap.volume() * 0.00124, 2))
        radii.append(cap.bounding_box()[3])
    lids = [tray(folder / f"lid{side}.stl") for side in "LR"]
    gaps = []
    for index, (x, y) in enumerate(locations("pots"), 1):
        ref = f"P{index}"
        pot = panel[ref]
        assert pot["value"] == "RK09K1130AAU"
        pads = {n: (a + 4, b + 4, net) for n, a, b, w, h, net in pot["pads"]}
        for n, signal in enumerate(["GND", f"W{index}", "+3V3A"], 1):
            p = (x - 7, y + (n - 2) * 2.5)
            assert pads[str(n)] == (*p, signal) and points[p].geom_type == "Point"
        for n, dy in [(1, -4.4), (2, 4.4)]:
            a, b, _ = pads[f"MP{n}"]
            assert np.allclose([a, b], [x, y + dy])
            g = slots.pop((x, y + dy))
            assert abs(g.length - 1.8) < 1e-6 and g.bounds[1] == g.bounds[3]
        lid = lids[int(x > 186)]
        clear(cyl(x, y, 8.24, 7.7, 9.9), lid, ref)
        assert (
            overlap(
                cyl(x, y, 8.36, 7.7, 9.9),
                lid,
            )
            > 1
        )
        rad = radii[int(3 <= index <= 6)]
        # Model the entire rotation as a solid cylinder around all 24 ribs.
        clear(cyl(x, y, rad * 2, 11, 25), lid, ref)
        for group, d in [("keys", 4.5), ("leds", 1.35), ("screws", 3)]:
            for i, pt in enumerate(locations(group), 1):
                gaps.append((dist((x, y), pt) - rad - d, ref, group, i))
        for j, (cx, cy) in enumerate(locations("pots"), 1):
            if j != index:
                gaps.append((dist((x, y), (cx, cy)) - rad - radii[int(3 <= j <= 6)], ref, "pots", j))
        for j, (dx, dy) in enumerate(locations("digits"), 1):
            gap = dist((0, 0), (max(0, abs(x - dx) - 6.8), max(0, abs(y - dy) - 10))) - rad
            gaps.append((gap, ref, "digits", j))
        for j, (sx, sy, *_) in enumerate(locations("slides"), 1):
            gaps.append((dist((x, y), (sx, sy)) - rad - 6.5, ref, "slides", j))
        # Bound the pivot and 25.5 mm rightward arm through its full travel.
        half_height = 25.5 * sin(radians(locations("leverLimit"))) + 6
        dx = max(0, 292 - 8 - x, x - 292 - 31.5)
        dy = max(0, abs(78 - y) - half_height)
        gaps.append((dist((0, 0), (dx, dy)) - rad, ref, "lever", 1))
    assert not slots and min(gaps)[0] > 1.5
    # At full CCW, the normal to the flat is 40° clockwise from twelve in the
    # drawing. Rotate 90° CW for the PCB and half of the 280° mechanical travel.
    angle = radians(40 + 90 + 280 / 2)
    assert np.allclose([sin(angle), cos(angle)], [-1, 0])
    return dict(
        shafts=10,
        spring_sensitivity=beam(),
        PCB_to_lid_mm=10,
        socket_depth_mm=9,
        nominal_skirt_gap_mm=1,
        flat_engagement_mm=5.8,
        spring_interference_mm=0.15,
        nearest_feature=list(min(gaps)[1:]),
        nearest_feature_gap_mm=round(min(gaps)[0], 3),
    )


def drawing():
    import trimesh
    from c47_plug_card import AMBER, BLUE, GREEN, INK, PALE, sheet

    s, text, line, rect, _ = sheet("C48B rotary controls • Check pointer alignment")
    text(11, 14, "AFX–1000C    /    C48B     •     ROTARY CONTROLS", 3.55, BLUE, True)
    text(199, 14, "UNPOWERED TRIAL", 3.55, AMBER, True, "end")
    text(11, 26, "Check the pointer before printing ten", 6.45, INK, True)
    text(11, 35, "Look down on the shaft with all three pins on the left. Gently find the two stops.", 3.5)
    text(11, 41, "At half travel the flat should face the pins and the pointer should face the rear.", 3.5)

    def circle(x, y, r, fill="white", stroke=INK):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width=".35"/>')

    def polar(x, y, r, a):
        return x + r * sin(radians(a)), y - r * cos(radians(a))

    def polygon(points, fill):
        coords = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
        s.append(f'<polygon points="{coords}" fill="{fill}"/>')

    for i, (theta, title) in enumerate([(-140, "Full CCW"), (0, "Midpoint"), (140, "Full CW")]):
        x, y = 41 + 64 * i, 74
        rect(x - 30, 48, 60, 58, PALE)
        line([polar(x, y, 22, t) for t in range(-140, 141)], BLUE, 0.36)
        for a in (-140, 0, 140):
            line([polar(x, y, 20, a), polar(x, y, 23, a)], BLUE, 0.55)
        circle(x, y, 16)
        for j in range(3):
            rect(x - 24, y + 6 * j - 7.5, 3, 3, INK)
        polygon([polar(x, y, 12, a + theta) for a in range(-30, 211)], GREEN)
        line([polar(x, y, 12.8, theta), polar(x, y, 19.5, theta)], AMBER, 1.4)
        text(x, 102, title, 3.65, INK, True, "middle")
    text(
        11,
        114,
        "Green shows the shaft cross-section. Orange marks the pointer. Nominal travel is 280°.",
        3.45,
    )
    text(11, 126, "Small knob section", 4.3, BLUE, True)
    text(119, 126, "Actual-size trial", 4.3, BLUE, True)
    # Section taken from the production-orientation print and restored to installed axes.
    knob = trimesh.load_mesh(ROOT / "rotary/knob.stl")
    knob.apply_translation([-9.8, -9.8, -14])
    knob.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    (outline,) = knob.section([0, 1, 0], [0, 0.01, 0]).discrete

    def mapped(seq):
        return [(58 + 4 * x, 190 - 4 * z) for x, z in seq]

    polygon(mapped([(x, z) for x, _, z in outline]), INK)
    polygon(mapped([(-3, -5), (-3, 2), (-1.5, 2), (-1.5, 9), (3, 9), (3, -5)]), GREEN)
    rect(12, 194, 29.4, 9.6, PALE, BLUE)
    rect(74.6, 194, 29.4, 9.6, PALE, BLUE)
    text(12, 132, "D seat", 3.35, BLUE, True)
    line([(26, 131), (37, 131), (51, 163)], BLUE, 0.5)
    text(104, 132, "Spring", 3.35, AMBER, True, "end")
    line([(88, 131), (83, 131), (73, 180)], AMBER, 0.5)
    text(26.7, 200, "Lid", 3.25, BLUE, True, "middle")
    text(89.3, 200, "Lid", 3.25, BLUE, True, "middle")
    text(58, 216, "1 mm nominal skirt gap", 3.5, GREEN, True, "middle")
    cx, cy = 157, 170
    for r in [9.8, 14.8]:
        circle(cx, cy, r, "none", BLUE)
    for a in range(-140, 141, 10):
        mark = 4 if a % 70 == 0 else 2
        line([polar(cx, cy, 25 - mark, a), polar(cx, cy, 25, a)], INK, 0.45)
    for a, t in [(-140, "MIN"), (0, "12"), (140, "MAX")]:
        x, y = polar(cx, cy, 29, a)
        text(x, y + 1.1, t, 3.05, GREEN, True, "middle")
    for dx, dy in [(-7, -2.5), (-7, 0), (-7, 2.5)]:
        circle(cx + dx, cy + dy, 0.5, INK)
    for dy in (-4.4, 4.4):
        line([(cx - 0.9, cy + dy), (cx + 0.9, cy + dy)], INK, 1.8)
    line([(cx - 2, cy), (cx + 2, cy)], INK)
    line([(cx, cy - 2), (cx, cy + 2)], INK)
    text(cx, 203, "Pin row left, pin 1 at top.", 3.4, INK, True, "middle")
    text(cx, 210, "Blue circles show both sizes.", 3.25, INK, False, "middle")
    text(cx, 216, "Check orientation on a sample.", 3.25, INK, False, "middle")
    rect(11, 224, 188, 36, PALE)
    text(16, 233, "Print the pointer face down. Keep support material out of the socket.", 3.6, GREEN, True)
    text(
        16, 241, "Start with one small knob and one large dial. Seat each gently by hand on a supported", 3.4
    )
    text(
        16, 248, "sample. Reject any split layers, binding, slipping or rubbing. Check the full rotation", 3.4
    )
    text(16, 255, "again with the actual lid and film. Never use the shaft stops to force alignment.", 3.4)
    text(11, 269, "Print A4 at 100%. Check the scale bar. See c48/ROTARY.md for test conditions.", 3.4)
    line([(11, 281), (111, 281)])
    for i in range(11):
        line([(11 + 10 * i, 281), (11 + 10 * i, 276 if i % 5 == 0 else 278)])
    text(116, 282, "100 mm", 3.5, INK, True)
    text(199, 282, "ENGINEERING HOLD", 3.35, AMBER, True, "end")
    return "\n".join(s + ["</g></svg>"]) + "\n"
