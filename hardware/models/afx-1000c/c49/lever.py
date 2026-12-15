"""Compare stop contact on the archived C49 fit coupon and full lid, in mm."""

from io import BytesIO
from math import cos, sin, tau
from pathlib import Path

import trimesh
from shapely.affinity import rotate, translate
from shapely.geometry import Point, Polygon


def section(mesh, height):
    loops = mesh.section([0, 0, 1], [0, 0, height]).discrete
    return [Polygon(points[:, :2]) for points in loops]


def contact(arm, stop, sign):
    def hits(angle):
        return rotate(arm, sign * angle, origin=(0, 0)).intersects(stop)

    low, high = 0.0, 30.0
    assert not hits(low) and hits(high)
    for _ in range(22):
        mid = (low + high) / 2
        if hits(mid):
            high = mid
        else:
            low = mid
    return high


def inspect(read):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")

    def mesh(stem):
        data = read("review/trial/stl/" + stem + ".stl")
        obj = trimesh.load_mesh(BytesIO(data), file_type="stl")
        assert obj.is_watertight
        return obj

    moving = mesh("lever")
    (arm,) = section(moving, 6)
    (shaft,) = section(moving, 2)
    radius = max(Point(0, 0).distance(Point(p)) for p in shaft.exterior.coords)
    assert abs(radius - 4.8) < 0.001
    offsets = [(0, 0)] + [(0.23 * cos(i * tau / 32), 0.23 * sin(i * tau / 32)) for i in range(32)]
    result = {}
    # Print coordinates. Y is mirrored from the front panel drawing.
    for name, x, y in [("fit", 51, 126), ("lidR", 292, 79)]:
        base = mesh(name)
        center = Point(x, y)
        (bore,) = [p for p in section(base, 9) if p.contains(center) and 79 < p.area < 81]
        assert center.distance(bore.exterior) > radius + 0.23
        posts = section(base, 11)
        limits = []
        for sign in (1, -1):
            expected = Point(x + 19.817, y + sign * 16.048)
            (post,) = [p for p in posts if p.centroid.distance(expected) < 0.01 and 19 < p.area < 20]
            limits.append([contact(arm, translate(post, -x - dx, -y - dy), sign) for dx, dy in offsets])
        counts = 4096 / 360
        travel = sum(side[0] for side in limits) * counts
        # Different radial seats at the same stop. No claim about bearing
        # friction, actual return forces, print error or magnet eccentricity.
        spread = max(max(side) - min(side) for side in limits) * counts
        assert abs(travel - 438) < 0.2 and abs(limits[0][0] - limits[1][0]) < 0.01
        result[name] = dict(
            centered_counts=round(travel, 3),
            contact_degrees=[round(side[0], 4) for side in limits],
            seat_spread_counts=round(spread, 3),
            home_threshold_counts=round(0.015 * travel, 3),
        )
    return result


if __name__ == "__main__":
    import json

    print(json.dumps(inspect(lambda path: Path(path).read_bytes()), indent=2))
