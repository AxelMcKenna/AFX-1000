"""Check insertion using swept solids against the exported (mirrored) print meshes."""

from math import cos, pi, sin

import manifold3d as m
import numpy as np
import trimesh

M = m.Manifold
CENTRES = (235, 259, 294, 318)


def mesh(path):
    stl = trimesh.load_mesh(path)
    assert stl.is_volume and len(stl.split()) == 1, path
    result = M(m.Mesh(np.array(stl.vertices, dtype="float32"), np.array(stl.faces, dtype="uint32")))
    assert result.status() == m.Error.NoError and result.volume() > 0
    return result


def box(x0, x1, y0, y1, z0, z1):
    return M.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def tray(path):
    return mesh(path).mirror((0, 1, 0)).translate((0, 157, 0))


def overlap(a, b):
    intersection = a ^ b
    assert intersection.status() == m.Error.NoError
    v = intersection.volume()
    assert v >= -1e-5
    return max(0, v)


def clear(a, b, label):
    v = overlap(a, b)
    assert v < 1e-4, (label, v)


def sweep(block, vector):
    # The convex hull spans every intermediate position of a translating solid.
    # Conservatively fill concavities. Sweep the body, barrel and tails separately.
    result = (block + block.translate(vector)).hull()
    assert result.status() == m.Error.NoError and result.volume() >= block.volume() - 1e-5
    return result


def jack(x, maxima=True):
    # AVK.3.662.0005 front face at y=2.4. 0-6 +/-0.1 mm, 6-20 +/-0.2 mm.
    # Enlarge the cylinder by the possible 8 +/-0.2 mm centre height variation.
    width, depth, height, diameter, length = (
        (10.2, 10.4, 13.4, 9.0, 9.5) if maxima else (10, 10, 13.1, 8.4, 9.3)
    )
    return {
        "body": box(x - width / 2, x + width / 2, 2.4, 2.4 + depth, 12, 12 + height),
        "nose": M.cylinder(length, diameter / 2, quality=96).rotate((90, 0, 0)).translate((x, 2.4, 20)),
        # Bound both tabs, solder and sleeving together. Cable dressing below the
        # rails is an assembly requirement, not a prediction of flexible motion.
        "terminations": box(x - 2.6, x + 2.6, 4.7, 12.7, 6.8, 12),
        "pair": box(x - 2.6, x + 2.6, 6, 16.6, 3.9, 7),
    }


def bend(x):
    # The jacket leaves the split pair at y=16.6. Bound a 2.5 mm OD cable
    # with 12 chord hulls. Add 0.05 mm for sagitta and polygon approximation.
    sign = 1 if x == 235 else -1
    r = 6.5
    assert 1.30 * cos(pi / 32) > 1.25 + r * (1 - cos(pi / 48))
    points = [(x + sign * r * (1 - cos(i * pi / 24)), 16.6 + r * sin(i * pi / 24)) for i in range(13)]
    points.append((x + sign * 10, 23.1))
    discs = [M.cylinder(2.6, 1.30, quality=32).translate((u, v, 3.8)) for u, v in points]
    for a, b in zip(discs, discs[1:]):
        yield (a + b).hull()


def fit(old, path, padded):
    previous = tray(old)
    base = tray(path / "baseR.stl")
    coupon = mesh(path / "rcaFit.stl").mirror((0, 1, 0)).translate((224, 29, 0))
    crop = base ^ box(224, 246, 0, 29, 0, 29)
    # ASCII STL rounding at the 200+ mm global offset.
    error = (crop - coupon).volume() + (coupon - crop).volume()
    assert error < 0.03, error
    key = mesh(path / "jackKey.stl").rotate((90, 0, 0))
    adjusted = mesh(padded).rotate((90, 0, 0))
    # Check the inherited tray, seam, screw pilots and all four PCB standoffs.
    delta = (base - previous) + (previous - base)
    for x in CENTRES:
        delta = delta - box(x - 8.01, x + 8.01, -0.1, 25.01, 2.39, 28)
    assert delta.volume() < 0.05, delta.volume()
    for x, y in ((193, 6), (193, 151), (328, 6), (328, 151)):
        clear(base, M.cylinder(15, 1.24, quality=48).translate((x, y, 25.1)), "case pilot")
    # Model the panel underside and trimmed switch leads above the rear row.
    panel = box(222, 330, 4, 34, 26.9, 31)
    # The 2-pin DRY plug projects below the panel behind input/output row.
    # Allow the body and mating housing within a 10 x 10 mm plan envelope.
    plug = box(294.75, 304.75, 21, 31, 10, 29.4)
    clear(base, plug, "DRY plug to tray")
    straight = box(318 - 1.25, 318 + 1.25, 16.6, 26, 3.85, 6.35)
    assert overlap(base, straight.translate((0, 10.1, 0))) > 1
    results = []
    for x in CENTRES:
        nominal = jack(x, False)
        original = overlap(previous, sweep(nominal["body"], (0, 10.1, 0)))
        assert original > 50
        for name, solid in jack(x).items():
            clear(base, sweep(solid.translate((0, 10.1, 0)), (0, 0, 30)), (x, name, "lower"))
            clear(base, sweep(solid, (0, 10.1, 0)), (x, name, "slide"))
            clear(panel, solid, (x, name, "panel"))
            clear(plug, solid, (x, name, "DRY plug"))
        for piece in bend(x):
            clear(base, sweep(piece.translate((0, 10.1, 0)), (0, 0, 30)), (x, "bend entry"))
            clear(base, sweep(piece, (0, 10.1, 0)), (x, "bend slide"))
            clear(plug, piece, (x, "bend to DRY plug"))
        for gate, parts in [(key, jack(x)), (adjusted, nominal)]:
            installed = gate.translate((x, 16.15, 12))
            path_gate = sweep(installed, (0, 0, 30))
            clear(base, path_gate, (x, "key entry"))
            clear(panel, installed, (x, "key to leads"))
            clear(plug, installed, (x, "key to DRY plug"))
            for name, solid in parts.items():
                clear(solid, path_gate, (x, "key to", name))
            assert overlap(installed, nominal["body"].translate((0, 1.1, 0))) > 1
        # Connector sleeve shoulder can enter the local 0.8 mm relief.
        shoulder = M.cylinder(8, 7, quality=72).rotate((90, 0, 0)).translate((x, 0.8, 20))
        clear(base, shoulder, (x, "plug"))
        results.append(dict(x_mm=x, legacy_slide_overlap_mm3=round(original, 2), new_sweeps_clear=True))
    return dict(
        stations=results,
        coupon_difference_mm3=round(error, 4),
        cable_bend_radius_mm=6.5,
        cable_od_max_mm=2.5,
        key_takeup_example_mm=0.7,
        min_body_side_gap_mm=0.35,
        nominal_barrel_above_wall_mm=6.9,
        nominal_barrel_from_relief_mm=7.7,
        minimum_lead_to_body_mm=1.5,
        minimum_lead_to_key_mm=4.9,
        wire_channel_width_mm=6.2,
    )
