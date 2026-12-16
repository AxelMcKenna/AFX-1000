"""J4 cord experiment. Nominal centre lines, in mm. Never modify the purchase schedule here."""

import math
from itertools import combinations, pairwise

import numpy as np
from c20_fit import M, box, clear
from c47_rca import rounded

STEP = 9
MAX_LIFT = 30
ERRORS = (-0.5, 0, 0.5)
RADIUS = 6
OD = 1.9
# Same termination allowances as the plug screen. Only the span between
# the W surface and the XH wire face is exposed in the cord trial.
ENDS = 4.1 + 10
# Tangent arcs use chords of at most 7.5 degrees in rounded().
SAG = RADIUS * (1 - math.cos(math.pi / 48))
TAPS = {3: (131, 138), 4: (139, 146)}


def route(pin, lift, crest):
    """Fillet the two exits, the W return and the transition to the lid-fixed tap section."""
    w = 49 + (pin - 1) * 2.5
    p = 163.5 - (pin - 1) * 2.5
    y = 64 - 3 * (pin - 1)
    z = lift + 11.4
    corners = [
        (w, 38.7, 8),
        (w, 38.7, 19),
        (w + (crest - 38.7) / math.sqrt(3), crest, 19),
        (128, y, z),
        (p - (y - 46) / math.sqrt(3), y, z),
        (p, 46, z),
        (p, 46, z + 8),
    ]
    path, length = rounded(corners, RADIUS)
    return np.asarray(path), length + ENDS


def solve(pin, lift, target):
    lo, hi = 50, 94
    assert route(pin, lift, lo)[1] <= target <= route(pin, lift, hi)[1]
    for _ in range(20):
        y = (lo + hi) / 2
        path, length = route(pin, lift, y)
        if length < target:
            lo = y
        else:
            hi = y
    assert abs(length - target) < 0.0001
    return path, y


def distance(a, b):
    """Minimum distance between polylines. Check all segment pairs including skew interiors."""
    u, v = np.diff(a, axis=0)[:, None, :], np.diff(b, axis=0)[None, :, :]
    r = a[:-1, None, :] - b[None, :-1, :]

    def dot(x, y):
        return np.sum(x * y, axis=-1)

    aa, bb, ab = dot(u, u), dot(v, v), dot(u, v)
    ar, br = dot(u, r), dot(v, r)
    assert min(aa.min(), bb.min()) > 0

    def norm2(s, t):
        d = r + np.asarray(s)[..., None] * u - np.asarray(t)[..., None] * v
        return dot(d, d)

    # On each of the four edges the minimiser is just a point projection.
    best = min(
        min(
            norm2(k, np.clip((br + ab * k) / bb, 0, 1)).min(),
            norm2(np.clip((ab * k - ar) / aa, 0, 1), k).min(),
        )
        for k in (0, 1)
    )
    det = aa * bb - ab**2
    active = det > 1e-13 * aa * bb
    denom = np.where(active, det, 1)
    s, t = (ab * br - bb * ar) / denom, (aa * br - ab * ar) / denom
    interior = active & (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1)
    return math.sqrt(min(best, np.min(norm2(s, t), where=interior, initial=np.inf)))


def measure(lift, step=STEP):
    lines, crests = [], []
    for pin in range(1, 5):
        path, y = solve(pin, lift, 170 - (pin - 1) * step)
        lines.append(path)
        crests.append(y)
    closest = min(distance(a, b) for a, b in combinations(lines, 2))
    return lines, crests, closest


def check(wires, paths, fixed, panel, *, onboard=False, trial=None):
    # Interior crossing, separated skew lines, parallel runs and an end stop.
    axis = np.array([[-1, 0, 0], [1, 0, 0]], dtype=float)
    for line, d in [
        ([[0, -1, 0], [0, 1, 0]], 0),
        ([[0, -1, 2], [0, 1, 2]], 2),
        ([[-2, 2, 0], [0, 2, 0]], 2),
        ([[4, 0, 0], [6, 0, 0]], 3),
    ]:
        assert abs(distance(axis, np.array(line, dtype=float)) - d) < 1e-10
    leads = [r for r in wires if r["from"] == "P.J4"]
    assert len(leads) == 4
    for i, r in enumerate(leads):
        assert r["pin"] == r["target_pin"] == str(i + 1) and r["to"] == "W.J4" and r["awg"] == "22"
        assert [float(r[k]) for k in ("x1", "y1", "x2", "y2", "length_mm", "lift_mm")] == [
            163.5 - 2.5 * i,
            46,
            49 + 2.5 * i,
            38.7,
            170,
            40,
        ]
    # A circumscribing sphere for insulation, including chord error.
    ball = M.sphere(1.04, quality=16)
    raw = ball.to_mesh()
    tris = raw.vert_properties[raw.tri_verts, :3]
    normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    assert (np.sum(normals * tris[:, 0], axis=1) / np.linalg.norm(normals, axis=1)).min() > OD / 2 + SAG

    # Broad phase includes only objects that could meet a link in tray coordinates.
    def nearby(obj, others):
        bounds = np.array([item.bounding_box() for item in others])
        low, high = np.split(np.array(obj.bounding_box()), 2)
        return [
            others[j] for j in np.where(np.all((bounds[:, :3] < high) & (low < bounds[:, 3:]), axis=1))[0]
        ]

    static = [*fixed.values(), *paths["W.J3"], *paths["W.J24"]]
    moving = [obj for name, obj in panel.items() if name != "display"]
    if not onboard:
        moving.append(box(118, 135, 37.75, 50.25, 9.25, 21.75))
    records = []
    if trial is None:
        heights = range(MAX_LIFT + 1)
        spans = [170 - i * STEP for i in range(4)]
        solver = solve
        errors = ERRORS
    else:
        assert onboard
        heights, spans, solver, errors = trial
        assert len(errors) == 3 and errors[0] < errors[1] == 0 < errors[-1]
    for lift in heights:
        # For every pair check the full 3 x 3 cross-product. Shell and
        # sleeve checks depend on one lead at a time, so three per pin.
        runs = [[solver(i + 1, lift, spans[i] + err) for err in errors] for i in range(4)]
        crests = [run[1][1] for run in runs]
        closest = min(distance(a, b) for one, two in combinations(runs, 2) for a, _ in one for b, _ in two)
        gap = closest - 2 * SAG - OD
        assert gap > 0.1, (lift, gap)
        # Inner leads have a straight zone for each proposed insulating sleeve.
        # No assumption that the real splice, capacitor legs or ties fit inside it.
        sleeves = {}
        for pin, (x0, x1) in ({} if onboard else TAPS).items():
            y, z = 64 - 3 * (pin - 1), 11.4 + lift
            for path, _ in runs[pin - 1]:
                assert any(
                    a[0] < x0 and b[0] > x1 and np.allclose([a[1:], b[1:]], [y, z], atol=1e-8, rtol=0)
                    for a, b in pairwise(path)
                )
            sleeves[pin] = box(x0, x1, y - 1.6, y + 1.6, z - 1.6, z + 1.6)
        if sleeves:
            clear(*sleeves.values(), "sleeves")
        objects = static + [obj.translate((0, 0, lift)) for obj in moving]
        for sleeve in sleeves.values():
            for obj in nearby(sleeve, objects):
                clear(sleeve, obj, ("tap", lift))
        for pin, run in enumerate(runs, 1):
            for path, _ in run:
                assert path[:, 2].min() >= 8 and path[:, 2].max() <= 19.4 + lift + 1e-5
                candidates = objects + [v for k, v in sleeves.items() if k != pin]
                for a, b in pairwise(path):
                    lo = np.minimum(a, b) - 1.04
                    hi = np.maximum(a, b) + 1.04
                    bounds = box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
                    obstacles = nearby(bounds, candidates)
                    if obstacles:
                        link = M.batch_hull([ball.translate(tuple(pt)) for pt in (a, b)])
                        for obj in obstacles:
                            if obj is fixed["W"] and a[2] == 8:
                                continue
                            clear(link, obj, (lift, pin, a, b))
        records.append(
            dict(
                lift_mm=lift,
                **{f"w{i + 1}_corner_y_mm": round(y, 3) for i, y in enumerate(crests)},
                min_sampled_gap_lower_mm=math.floor(gap * 1000) / 1000,
            )
        )
    if trial is not None:
        return records
    # A negative control for the same path family. Use upper bound for
    # overlap, since a chord can miss the real arc on either side.
    # 8 mm steps pass nominally but fail with only 0.2 mm opposing offsets.
    a, _ = solve(1, 10, 169.8)
    b, _ = solve(2, 10, 162.2)
    assert distance(a, b) + 2 * SAG < OD
    assert route(4, 40, 50)[1] > 170 - 3 * STEP
    for lift in (0, MAX_LIFT):
        assert measure(lift, 0)[2] + 2 * SAG < OD
        assert measure(lift, 7.5)[2] + 2 * SAG < OD
    return records
