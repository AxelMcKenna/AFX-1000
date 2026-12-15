"""Closed-case routes for four shielded leads, in the tray's millimetre frame."""

import json
import math
from itertools import pairwise

import numpy as np
from c20_fit import CENTRES, M, box, clear, jack, mesh, overlap, sweep, tray
from c46_blanks import cyl
from c47_design import ROOT
from verify_c42_fit import ORIGINS, table

# X after the initial rise, then optional high-level steering point.
PATHS = {
    "J_IN1": ("IN_L", 236, []),
    "J_IN2": ("IN_R", 247, [(247, 69)]),
    "J_OUT1": ("OUT_L", 286, []),
    "J_OUT2": ("OUT_R", 325, [(325, 79)]),
}
RADIUS = 7.0
START = 8.0
HIGH = 23.8
TURN = 23.65
END = 14.0


def rounded(points, radius=RADIUS):
    """Tangent arcs in the plane of each corner. Return exact length and drawing chords."""
    pts = np.array(points, dtype=float)
    path = [pts[0]]
    length = 0
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u = (b - a) / np.linalg.norm(b - a)
        v = (c - b) / np.linalg.norm(c - b)
        angle = math.acos(u @ v)
        setback = radius * math.tan(angle / 2)
        tangent = b - u * setback
        assert (tangent - path[-1]) @ u > 0, "Bends overlap"
        length += np.linalg.norm(tangent - path[-1]) + radius * angle
        toward = (v - u * math.cos(angle)) / math.sin(angle)
        n = math.ceil(angle / (math.pi / 24))
        for theta in np.linspace(0, angle, n + 1):
            path.append(tangent + radius * (math.sin(theta) * u + (1 - math.cos(theta)) * toward))
    assert (pts[-1] - path[-1]) @ (pts[-1] - pts[-2]) > 0
    return path + [pts[-1]], float(length + np.linalg.norm(pts[-1] - path[-1]))


def routes(turn=TURN, start=START):
    data = (ROOT / "assembly.html").read_text().split("const boards=")[1]
    parts = json.JSONDecoder().raw_decode(data)[0][0]["parts"]
    dx, dy, z = ORIGINS["A"]
    paths = {}
    rows = []
    for x, (ref, (net, lane, extra)) in zip(CENTRES, PATHS.items(), strict=True):
        a, b = parts[ref]["pads"]
        assert (a[0], a[-1], b[0], b[-1]) == ("1", net, "2", "GND")
        assert a[1] == b[1] and abs(b[2] - a[2] - 2.54) < 1e-6
        tx, ty = dx + a[1], dy + (a[2] + b[2]) / 2
        pts = [
            (x, 16.6, start),
            (x, turn, start),
            (lane, turn, HIGH),
            *((u, v, HIGH) for u, v in extra),
            (tx, ty, HIGH),
            (tx, ty, END),
        ]
        paths[net], length = rounded(pts)
        rows.append(
            dict(
                jack_x_mm=x,
                signal=net,
                board="A." + ref,
                tip_pin=1,
                sleeve_pin=2,
                pad_x_mm=tx,
                tip_y_mm=round(dy + a[2], 2),
                sleeve_y_mm=round(dy + b[2], 2),
                jacket_arc_and_straight_mm=round(length, 2),
                board_split_height_mm=END - z,
                trial_cord_mm=math.ceil((length + 40) / 5) * 5,
            )
        )
    return paths, rows


def check(folder):
    paths, rows = routes()
    bodies = {
        "tray": tray(folder / "baseR.stl"),
        "insert": mesh(folder / "trialA.stl").mirror((0, 1, 0)).translate((222, 133, 6.4)),
        "lid and tails": box(208, 332, 4, 153, 26.9, 31),
        "DRY housing": box(294.75, 304.75, 21, 31, 10, 29.4),
    }
    key = mesh(folder / "jackKey.stl").rotate((90, 0, 0))
    for x in CENTRES:
        retainer = key.translate((x, 16.15, 12))
        bodies[f"key {x}"] = retainer
        # Both insulated conductors from beneath the AV-5 to the jacket.
        # This envelope includes the tab joints and is allowed to meet them.
        pair = box(x - 2.6, x + 2.6, 6, 16.6, 3.9, START + 1.25)
        clear(bodies["tray"], sweep(pair.translate((0, 10.1, 0)), (0, 0, 30)), ("drop", x))
        clear(bodies["tray"], sweep(pair, (0, 10.1, 0)), ("slide", x))
        clear(pair, sweep(retainer, (0, 0, 30)), ("retainer", x))
        for name, solid in jack(x).items():
            if name != "pair":
                bodies[f"jack {x} {name}"] = solid
    for x in (226, 318):
        for y in (37, 129):
            bodies[f"driver {x} {y}"] = cyl(x, y, 8, 8, 55)
    # Check the inscribed radius of the polyhedral ball including the
    # maximum deviation of a 7 mm arc from each chord.
    ball = M.sphere(1.40, quality=16)
    raw = ball.to_mesh()
    tris = raw.vert_properties[raw.tri_verts, :3]
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    support = np.sum(normals * tris[:, 0], axis=1) / np.linalg.norm(normals, axis=1)
    assert support.min() > 1.25 + RADIUS * (1 - math.cos(math.pi / 48)), support.min()

    def envelope(pts):
        balls = [ball.translate(tuple(point)) for point in pts]
        return [M.batch_hull([a, b]) for a, b in pairwise(balls)]

    previous = []
    for net, points in paths.items():
        tube = envelope(points)
        # Each preformed jacket is introduced with its jack while A is out.
        # Check the downward entry and slide against the tray and earlier leads.
        for link in tube:
            entry = link.translate((0, 10.1, 0))
            for motion in [sweep(entry, (0, 0, 30)), sweep(link, (0, 10.1, 0))]:
                clear(motion, bodies["tray"], ("entry", net))
                for other, pieces in previous:
                    for part in pieces:
                        clear(motion, part, ("entry", net, other))
        for tag, obj in bodies.items():
            for link in tube:
                clear(link, obj, (net, tag))
        if net == "OUT_R":
            # Reproduce the low, late route catching the post. Require the
            # new exit to tolerate the same error plus 1.5 mm of reserve.
            low = envelope(routes(TURN + 1, 5.65)[0][net])
            post = cyl(318, 37, 7.6, 2.4, 6.4)
            assert any(overlap(sweep(link, (0, 10.1, 0)), post) > 0.001 for link in low)
            # Enclose the round post including the polygon error. Use a
            # rounded offset at its upper edge for a Euclidean clearance.
            margin = M.sphere(1.62, quality=16)
            assert support.min() * 1.62 / 1.40 > 1.5
            assert 3.82 * math.cos(math.pi / 64) > 3.8
            enlarged = cyl(318, 37, 7.64, 2.4, 6.4).minkowski_sum(margin)
            for link in envelope(routes(TURN + 1)[0][net]):
                clear(sweep(link, (0, 10.1, 0)), enlarged, "late bend clearance")
        previous.append((net, tube))
    return table(rows)
