"""Unpowered C47B connector blocks and first-bend envelopes in tray coordinates."""

import csv
import io
import json
import math
from itertools import pairwise

import c47_bundle
import numpy as np
from c20_fit import CENTRES, M, box, clear, jack, mesh, overlap, sweep, tray
from c46_blanks import cyl, export
from c47_design import ROOT
from c47_rca import rounded, routes
from verify_c42_fit import ORIGINS

# Connector name, number of positions, X or Y direction for the first bend.
HEADERS = {
    "P.J2": (2, "Y"),
    "P.J4": (4, "Y"),
    "P.J5": (5, "X"),
    "P.J6": (6, "X"),
    "W.J3": (2, "Y"),
    "W.J24": (3, "X"),
}
LIFT = 40
R = 6
STRAIGHT = 2
TAIL = 5
THROUGH = 4.1


def block(folder, ref, pins):
    # Use the plated pin row as the datum. The gauge is symmetric about it,
    # unlike a keyed housing. The larger mouth marks 1 on the wire side.
    ph = ref.startswith("W")
    pitch, height, end, side = (2, 8.2, 2.5, 3) if ph else (2.5, 10, 3, 4)
    count, direction = HEADERS[ref]
    along = (count - 1) * pitch + 2 * end
    x, y = pins[1]
    assert len(pins) == count
    for n, (u, v) in pins.items():
        assert (x - u, y - v) == (
            (pitch * (n - 1) * (-1 if ph else 1), 0) if direction == "Y" else (0, pitch * (n - 1))
        )
    xx = [pt[0] for pt in pins.values()]
    yy = [pt[1] for pt in pins.values()]
    sx, sy = (side, end) if direction == "X" else (end, side)
    guard = box(min(xx) - sx, max(xx) + sx, min(yy) - sy, max(yy) + sy, 0, height)
    solid = guard
    for n, (u, v) in pins.items():
        if ref == "W.J24" and n == 2:
            continue
        solid -= cyl(u, v, 1.4, -0.2, height + 0.2)
        if n == 1:
            solid -= cyl(u, v, 2.0, height - 0.6, height + 0.2)
    name = "plug" + ref.replace(".", "")
    actual = export(solid, folder / (name + ".stl"))
    assert abs(actual.bounding_box()[-1] - height) < 1e-4
    assert not overlap(actual, cyl(x, y, 1.96, height - 0.45, height + 0.1))
    for n, (u, v) in pins.items():
        probe = cyl(u, v, 1.36, 0, height)
        if ref == "W.J24" and n == 2:
            assert (probe - actual).volume() < 1e-4
        else:
            clear(actual, probe, (ref, n))
    dims = (along, 2 * side) if direction == "Y" else (2 * side, along)
    entry = dict(
        name=name,
        trial=1,
        additional=0,
        installed=0,
        x_mm=dims[0],
        y_mm=dims[1],
        z_mm=height,
        solid_g_total=round(actual.volume() * 0.00124, 2),
    )
    if not ph:
        guard = guard.mirror((0, 0, 1))
    return entry, guard.translate((0, 0, ORIGINS[ref[0]][2]))


def turn(row, height):
    ph = row["from"].startswith("W")
    axis = HEADERS[row["from"]][1]
    angle = row["from"] == "P.J4"
    straight = STRAIGHT + (1.5 if angle and row["pin"] == "1" else 0)
    vx, vy = (-0.5, math.sqrt(3) / 2) if angle else (axis == "X", axis == "Y")
    x, y, u, v = (float(row[k]) for k in ("x1", "y1", "x2", "y2"))
    sign = 1 if ph else -1
    z = ORIGINS[row["from"][0]][2] + sign * height
    pts = [(x, y, z)]
    for j in range(13):
        theta = math.pi * j / 24
        step = R * (1 - math.cos(theta))
        pts.append((x + step * vx, y + step * vy, z + sign * (straight + R * math.sin(theta))))
    ex, ey, ez = pts[-1]

    # Screen only. Charge one mated height for the termination, then the
    # two straight allowances and a quarter-circle before the free span.
    def remaining(lift):
        span = math.dist((ex, ey, ez + lift), (u, v, 8 + TAIL))
        return int(row["length_mm"]) - height - straight - math.pi * R / 2 - span - TAIL - THROUGH

    closed, raised = remaining(0), remaining(int(row["lift_mm"]))
    assert min(closed, raised) > 0
    return pts, dict(
        header=row["from"],
        pin=row["pin"],
        to=row["to"],
        target_pin=row["target_pin"],
        signal=row["signal"],
        length_mm=row["length_mm"],
        straight_mm=straight,
        bend="30 deg left of +Y" if angle else "toward " + axis,
        x_mm=round(ex, 3),
        y_mm=round(ey, 3),
        z_mm=round(ez, 2),
        closed_balance_mm=round(closed, 2),
        lift_mm=row["lift_mm"],
        raised_balance_mm=round(raised, 2),
    )


def check(folder, files, *, controller=None, cord_trial=None):
    data = ((controller or ROOT) / "assembly.html").read_text().split("const boards=")[1]
    maps = dict(zip("AWP", json.JSONDecoder().raw_decode(data)[0], strict=True))
    entries = []
    limits = []
    # Moving objects are checked at every height via their swept convex hull.
    # Static obstacles may extend above the tray and into the panel volume.
    fixed = {"tray L": tray(folder / "baseL.stl"), "tray R": tray(folder / "baseR.stl")}
    for name, x, y in [("W", 12, 60.7), ("A", 222, 133)]:
        fixed[name] = mesh(folder / ("trial" + name + ".stl")).mirror((0, 1, 0)).translate((x, y, 6.4))
    key = mesh(folder / "jackKey.stl").rotate((90, 0, 0))
    for x in CENTRES:
        fixed[f"jack {x}"] = jack(x)["body"]
        fixed[f"key {x}"] = key.translate((x, 16.15, 12))
    rear = []
    for points in routes()[0].values():
        balls = [M.sphere(1.4, quality=16).translate(tuple(p)) for p in points]
        rear.extend(M.batch_hull([a, b]) for a, b in pairwise(balls))
    panel = {"display": box(115, 147, 34, 57, 6, 25), "Seed": box(175, 194.25, 39, 94, 12, 29.4)}
    if controller:
        # Guard the entire projected C26 section throughout the lid travel.
        cap = maps["P"]["parts"]["C26"]
        assert cap["face"] == "B.Cu" and cap["value"] == "16ZLH470MEFC8X11.5"
        x, y = np.mean([p[1:3] for p in cap["pads"]], axis=0) + [4, 4]
        assert np.allclose([x, y], [146.66256, 40.63744], atol=0.00001, rtol=0)
        del panel["display"]
        guard = cyl(x, y, 9.52, 15.9, 29.4)
        for name, obj in fixed.items():
            clear(sweep(guard, (0, 0, LIFT)), obj, ("C26", name))
        panel["C26"] = guard
    for row in csv.DictReader(io.StringIO(files["mounts.csv"])):
        which = row["board"]
        x, y = float(row["x"]), float(row["y"])
        if which == "P":
            panel[f"head {x} {y}"] = cyl(x, y, 6, 26.9, 29.4)
        elif which != "case":
            fixed[f"head {x} {y}"] = cyl(x, y, 6, 8, 10.5)
    wires = list(csv.DictReader(io.StringIO(files["reach.csv"])))
    assert len(wires) == 21 and {w["from"] for w in wires} == HEADERS.keys()
    paths = {}
    for ref in HEADERS:
        board, part = ref.split(".")
        ph = board == "W"
        info = maps[board]["parts"][part]
        assert info["face"] == ("F.Cu" if ph else "B.Cu")
        dx, dy, _ = ORIGINS[board]
        pins = {int(p[0]): (round(dx + p[1], 3), round(dy + p[2], 3)) for p in info["pads"]}
        entry, body = block(folder, ref, pins)
        entries.append(entry)
        paths[ref] = [body]
        rows = [w for w in wires if w["from"] == ref]
        assert [int(w["pin"]) for w in rows] == [n for n in pins if ref != "W.J24" or n != 2]
        for row in rows:
            if controller and ref == "P.J4":
                continue  # All four full routes are checked below.
            pts, record = turn(row, entry["z_mm"])
            limits.append(record)
            # Boxes contain the full monotonic arc between consecutive points
            # and half the largest accepted insulation OD on every side.
            radius = 0.75 if ph else 0.95
            for a, b in pairwise(pts):
                coords = [
                    d for p, q in zip(a, b, strict=True) for d in (min(p, q) - radius, max(p, q) + radius)
                ]
                paths[ref].append(box(*coords))
    # The perpendicular spacing is a lower bound between translated
    # leads from the same row, even with J4's oblique departure.
    assert 2.5 * math.sqrt(3) / 2 > 1.9 and 2 > 1.5
    for ref, pieces in paths.items():
        ph = ref.startswith("W")
        for piece in pieces:
            travel = piece if ph else sweep(piece, (0, 0, LIFT))
            for name, obj in {**fixed, **panel}.items():
                clear(travel, obj, (ref, name))
            for obj in rear:
                clear(travel, obj, (ref, "RCA"))
            if ph:
                assert piece.bounding_box()[5] <= 26
            else:
                assert piece.bounding_box()[2] > 2.4
        for other, more in paths.items():
            if other <= ref:
                continue
            for a in pieces:
                for b in more:
                    obj = sweep(a, (0, 0, LIFT)) if ref[0] != other[0] else a
                    clear(obj, b, (ref, other))
    if cord_trial is not None:
        assert controller is not None
        return cord_trial(wires, paths, fixed, panel, rear)
    if controller:
        return c47_bundle.check(wires, paths, fixed, panel, onboard=True)
    return entries, limits, service_check(wires, paths, fixed), c47_bundle.check(wires, paths, fixed, panel)


def supply_trial(lift, diagonal=True):
    """One possible dressing line for the limiting pin, not a four-wire bundle."""
    # Quarter bend up from W, through the long span, and down from P.
    # At the P end turn 30 degrees toward the left of the tray in plan.
    y = 54.5 if diagonal else 58.1
    x = 163.5 - (y - 46) / math.sqrt(3) if diagonal else 163.5
    z = 11.4 + lift - (1.5 if diagonal else 0)
    points = [(49, 38.7, 8), (49, 38.7, 19), (49, y, 19), (x, y, z), (163.5, 46, z), (163.5, 46, 19.4 + lift)]
    path, length = rounded(points, radius=R)
    return path, float(length) + 10 + THROUGH


def service_check(wires, paths, fixed):
    # Charge the same mated-height and solder-tail allowances as for the
    # quick screen. A fixed cut length still needs a strain-free service loop.
    (row,) = [w for w in wires if w["from"] == "P.J4" and w["pin"] == "1"]
    assert [float(row[k]) for k in ("x1", "y1", "x2", "y2", "length_mm")] == [163.5, 46, 49, 38.7, 170]
    result = []
    # A sphere large enough to enclose the real insulation between chords.
    ball = M.sphere(1.08, quality=16)
    raw = ball.to_mesh()
    tris = raw.vert_properties[raw.tri_verts, :3]
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    support = np.sum(normals * tris[:, 0], axis=1) / np.linalg.norm(normals, axis=1)
    assert support.min() > 0.95 + R * (1 - math.cos(math.pi / 48))
    other_exits = []
    for lead in wires:
        if lead["from"] == "P.J4" and lead["pin"] != "1":
            pts, _ = turn(lead, 10)
            balls = [ball.translate(tuple(pt)) for pt in pts]
            other_exits.extend(M.batch_hull([a, b]) for a, b in pairwise(balls))
    for lift in range(0, LIFT + 1, 5):
        path, length = supply_trial(lift)
        _, square = supply_trial(lift, False)
        assert length < 170
        # The display wires share the P.J4 pocket. Reserve the actual can
        # with 2 mm extra motion here rather than excluding the whole pocket.
        can = box(118, 135, 37.75, 50.25, 9.25, 21.75).translate((0, 0, lift))
        obstacles = [*fixed.values(), can, *paths["W.J3"], *paths["W.J24"]]
        obstacles.extend(link.translate((0, 0, lift)) for link in other_exits)
        balls = [ball.translate(tuple(pt)) for pt in path]
        for i, (a, b) in enumerate(pairwise(balls)):
            link = M.batch_hull([a, b])
            for obstacle in obstacles:
                # The first straight meets the W pad by design.
                if i == 0 and obstacle is fixed["W"]:
                    continue
                clear(link, obstacle, ("J4.1", lift, i))
        result.append(
            dict(
                lift_mm=lift,
                diagonal_mm=round(length, 2),
                balance_mm=round(170 - length, 2),
                square_mm=round(square, 2),
                square_balance_mm=round(170 - square, 2),
            )
        )
    assert result[-1]["square_balance_mm"] < 0
    return result
