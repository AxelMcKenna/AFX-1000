"""Intersect component and tail boxes with the studio's installed STL surfaces in board coordinates."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh

HERE = Path(__file__).resolve().parent


def triangles(path):
    header = path.read_bytes()[:84]
    faces = np.fromfile(path, offset=84, dtype="(3,)f,(3,3)f,u2")["f1"].astype(float)
    if len(faces) != int.from_bytes(header[80:84], "little") or not np.isfinite(faces).all():
        raise ValueError(path)
    return faces


def overlap(tri, center, half):
    """Separating axes of each triangle against its paired axis-aligned box."""
    local = tri - center[:, None, :]
    edges = np.roll(local, -1, axis=1) - local
    cross = np.cross(edges[:, :, None, :], np.eye(3)).reshape(-1, 9, 3)
    normal = np.cross(edges[:, 0], edges[:, 1])
    axes = np.concatenate([cross, normal[:, None, :]], axis=1)
    radius = np.einsum("nak,nk->na", np.abs(axes), half)
    proj = np.einsum("nak,nvk->nav", axes, local)
    return np.all((proj.min(2) <= radius + 1e-10) & (proj.max(2) >= -radius - 1e-10), axis=1)


def screen(faces, lo, hi):
    a, b = faces.min(1), faces.max(1)
    usable = (a[:, 2] <= hi[:, 2].max()) & (b[:, 2] >= lo[:, 2].min())
    a, b, faces = a[usable], b[usable], faces[usable]
    tree = sh.STRtree(sh.box(a[:, 0], a[:, 1], b[:, 0], b[:, 1]))
    boxes = sh.box(lo[:, 0], lo[:, 1], hi[:, 0], hi[:, 1])
    i, j = tree.query(boxes)
    keep = (a[j, 2] <= hi[i, 2]) & (b[j, 2] >= lo[i, 2])
    i, j = i[keep], j[keep]
    if not len(i):
        return set()
    return set(i[overlap(faces[j], (lo[i] + hi[i]) / 2, (hi[i] - lo[i]) / 2)])


def floor_at(tri, x, y, base):
    """Highest shell surface under a point, interpolated in the XY projection."""
    a, b, c = tri.transpose(1, 0, 2)
    u, v = b - a, c - a
    denom = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    ids = np.flatnonzero(abs(denom) > 1e-10)
    dx, dy = x - a[ids, 0], y - a[ids, 1]
    r = (dx * v[ids, 1] - dy * v[ids, 0]) / denom[ids]
    s = (dy * u[ids, 0] - dx * u[ids, 1]) / denom[ids]
    z = a[ids, 2] + r * u[ids, 2] + s * v[ids, 2]
    mask = (r >= -1e-8) & (s >= -1e-8) & (r + s <= 1 + 1e-8) & (z <= base)
    return round(float(base - z[mask].max()), 4) if mask.any() else None


def measure(folder):
    data = json.loads((HERE.parent / "assembly.json").read_text())
    cad = HERE.parents[1]
    trial = json.loads((cad / "p06_contact_trial/power/audit.json").read_text())
    assert trial["candidate_sha256"] == data["boards"]["power"]
    capture = json.loads((cad / "assembly_workflow/pcb_updates/r125/capture.json").read_text())
    base = next(b["z"] for b in capture["boards"] if b["id"] == "power")
    rows = data["component_envelopes"] + data["tail_envelopes"]
    lo = np.array([[a[0], a[1], z[0]] for ref, a, z in rows])
    hi = np.array([[a[2], a[3], z[1]] for ref, a, z in rows])

    def label(i):
        return f"{rows[i][0]} {'tail' if i >= len(data['component_envelopes']) else 'body'} {i}"

    meshes = sorted(p for p in folder.glob("*.stl") if not p.name.startswith(("r5_", "r6_")))
    assert len(meshes) == 34
    results = {}
    for p in meshes:
        tri = triangles(p)
        hit = screen(tri, lo, hi)
        near = screen(tri, lo - 0.25, hi + 0.25) - hit
        results[p.stem] = dict(
            facets=len(tri), surface_hits=sorted(map(label, hit)), extra_at_025=sorted(map(label, near))
        )
    shell = triangles(folder / "cooling_shell.stl")
    checks = {}
    for name, row in trial["contacts"].items():
        piece = row.get("insulator", row["rectangle"])
        a, b, c, d = piece["bounds_mm"]
        gaps = [
            floor_at(shell, x, y, base)
            for x in (a - 0.15, (a + c) / 2, c + 0.15)
            for y in (b - 0.15, (b + d) / 2, d + 0.15)
        ]
        checks[name] = dict(bounds_mm=piece["bounds_mm"], sampled_shell_gaps_mm=gaps)
    return dict(boards=data["boards"], box_count=len(rows), meshes=results, thermal=checks)


if __name__ == "__main__":
    result = measure(Path(sys.argv[1]))
    (HERE / "fit.json").write_text(json.dumps(result, indent=2) + "\n")
