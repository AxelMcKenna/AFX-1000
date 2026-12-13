"""Screen unpowered drop-in assembly against selected installed surfaces."""

# ruff: noqa: E402
import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "qualification"))
from fit import screen, triangles


def vertical_access(folder, bodies):
    """Find the first sampled rise above each front vertical header that touches installed hardware."""
    with (HERE / "pins.csv").open() as f:
        headers = {
            r["ref"] for r in csv.DictReader(f) if r["side"] == "F" and r["footprint"].endswith("_Vertical")
        }
    selected = [(ref, box, top) for ref, box, (_, top) in bodies if ref in headers]
    assert len(selected) == len(headers)
    steps = [h / 2 for h in range(1, 61)]
    probes = [
        (ref, h, (x - 0.25, y - 0.25, z), (u + 0.25, v + 0.25, z + h))
        for ref, (x, y, u, v), z in selected
        for h in steps
    ]
    lo = np.array([p[2] for p in probes])
    hi = np.array([p[3] for p in probes])
    hits = {ref: {} for ref in sorted(headers)}
    meshes = sorted(p for p in folder.glob("*.stl") if not p.name.startswith(("r5_", "r6_", "cooling_shell")))
    assert len(meshes) == 33
    for path in meshes:
        for i in sorted(screen(triangles(path), lo, hi)):
            ref, h = probes[i][:2]
            hits[ref].setdefault(path.stem, h)
    return dict(sampled_rise_mm=steps, xy_allowance_mm=0.25, first_contact_by_mesh_mm=hits)


def review(folder):
    data = json.loads((HERE.parent / "assembly.json").read_text())
    bodies = data["component_envelopes"]
    rows = bodies + data["tail_envelopes"]
    lo = np.array([[x, y, z] for _, (x, y, _, _), (z, _) in rows])
    hi = np.array([[x, y, z] for _, (_, _, x, y), (_, z) in rows])
    result = {}

    def labels(indices):
        return sorted({rows[i][0] + (" body" if i < len(bodies) else " tail") for i in indices})

    for name, path in [("T4 shell", HERE.parent / "cooling/t4/cad/shell.stl")] + [
        (k, folder / (k + ".stl")) for k in ["frame", "base_rear_panel", "cooling_fans"]
    ]:
        faces = triangles(path)
        sweep = hi.copy()
        sweep[:, 2] = np.maximum(hi[:, 2], faces[:, :, 2].max() + 1)
        installed = screen(faces, lo, hi)
        insertion = screen(faces, lo, sweep)
        extra = screen(faces, lo - 0.25, sweep + 0.25)
        result[name] = dict(
            sha256=sha256(path.read_bytes()).hexdigest(),
            installed=labels(installed),
            drop_in_only=labels(insertion - installed),
            extra_at_025=labels(extra - insertion),
        )
    return dict(
        boards=data["boards"],
        t4=json.loads((HERE.parent / "cooling/t4/inspection.json").read_text())["board_sha256"],
        boxes=len(rows),
        surfaces=result,
        vertical=vertical_access(folder, bodies),
    )


if __name__ == "__main__":
    (HERE / "access.json").write_text(json.dumps(review(Path(sys.argv[1])), indent=2) + "\n")
