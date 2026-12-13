"""Export metal STEP, replace only the installed shell mesh, and check installed clearances."""

import json
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import shapely as sh
import trimesh as tm
from design import (
    ACCESS_R,
    BOND,
    CLAMPS,
    FEET,
    FIN_H,
    FIN_W,
    FLOOR,
    GEL,
    HERE,
    PCB,
    PLATE,
    REGISTRATION,
    SPREAD,
    TAP_R,
    THICK,
    WINDOW,
    centered,
    layout,
    read,
    sections,
)

sys.path.insert(0, str(HERE.parent / "qualification"))
from fit import floor_at, screen, triangles


def block(x, y, w, h, z, t):
    return cq.Solid.makeBox(w, h, t, (x - w / 2, y - h / 2, z))


def cylinder(x, y, r, z, t):
    return cq.Solid.makeCylinder(r, t, (x, y, z))


def export(out, name, solids):
    obj = cq.Compound.makeCompound(solids)
    assert obj.isValid(), name
    obj.exportStl(str(out / (name + ".stl")), tolerance=0.01, angularTolerance=0.1)
    m = tm.load(out / (name + ".stl"))
    assert m.is_volume and abs(m.volume / obj.Volume() - 1) < 0.002, name
    return obj, m


def build(folder, out, *, profile_fn=sections, base_offset=centered, report=HERE / "layout.json"):
    out.mkdir(exist_ok=True, parents=True)
    d = layout(folder)
    x0, y0, x1, y1 = PLATE
    plate = cq.Solid.makeBox(x1 - x0, y1 - y0, THICK, (x0, y0, -THICK))
    drills = [
        cylinder(x, y, r, -THICK - 1, THICK + 2)
        for pts, r in [(d["access"], ACCESS_R), (CLAMPS + FEET, TAP_R)]
        for x, y in pts
    ]
    ribs = [block(x, (a + b) / 2, FIN_W, b - a, -THICK - FIN_H, FIN_H) for x, a, b in d["ribs"]]
    base = plate.cut(*drills).fuse(*ribs).clean()
    assert len(base.Solids()) == 1
    sink, metal = export(out, "sink", [base])
    cq.exporters.export(sink, str(out / "sink.step"))
    assembly = cq.Assembly(name="thermal_kit")
    assembly.add(sink, name="6061", color=cq.Color(0.17, 0.20, 0.24))
    shell = tm.load(folder / "cooling_shell.stl")
    assert shell.is_volume and shell.bounds[0, 2] == 0
    cuts = [cylinder(x, y, 2.2, -0.1, FLOOR + 0.2) for x, y in CLAMPS]
    parts = {"bond": [], "aln": [], "interface": [], "fasteners": [], "feet": [], "foot_screws": []}
    boxes = []
    openings = [sh.Point(x, y).buffer(2.2) for x, y in CLAMPS]
    for name, c in d["contacts"].items():
        tx, ty = c["center"]
        ox, oy = base_offset(name)
        x, y = tx + ox, ty + oy
        profile = profile_fn(name, c["size"])
        if ox or oy:
            assert len(profile) > 1
        w, h, _ = profile[0]
        parts["bond"].append(block(x, y, w, h, 0, BOND))
        z = BOND
        steps = []
        for level, (width, length, top) in enumerate(profile):
            sx, sy = (tx, ty) if level else (x, y)
            steps.append(block(sx, sy, width, length, z, top - z))
            boxes.append(
                (
                    name,
                    sx,
                    sy,
                    width / 2 + REGISTRATION + SPREAD,
                    length / 2 + REGISTRATION + SPREAD,
                    z,
                    top + 0.25 if top < 7 else PCB,
                )
            )
            z = top
        parts["aln"].append(steps[0].fuse(*steps[1:]) if len(steps) > 1 else steps[0])
        parts["interface"].append(block(tx, ty, *c["size"], PCB - GEL, GEL))
        cuts.append(block(x, y, w + 2 * WINDOW, h + 2 * WINDOW, -0.1, FLOOR + 0.2))
        openings.append(
            sh.box(x - w / 2 - WINDOW, y - h / 2 - WINDOW, x + w / 2 + WINDOW, y + h / 2 + WINDOW)
        )
        boxes.append((name, x, y, w / 2 + REGISTRATION + SPREAD, h / 2 + REGISTRATION + SPREAD, 0, BOND))
        for xx in (x - w / 2 - WINDOW, x, x + w / 2 + WINDOW):
            for yy in (y - h / 2 - WINDOW, y, y + h / 2 + WINDOW):
                assert floor_at(shell.triangles, xx, yy, PCB) == 5.1, name
    for x, y in CLAMPS:
        # Thread engagement shown at tap-drill diameter. M3x6, low profile.
        parts["fasteners"].append(cylinder(x, y, 3.5, FLOOR, 1.6).fuse(cylinder(x, y, TAP_R, FLOOR - 6, 6)))
        boxes.append((f"head {x},{y}", x, y, 4.25, 4.25, -3.2, 4.65))
    for x, y in FEET:
        z = -THICK - 26
        parts["feet"].append(
            cylinder(x, y, 9, z, 26).cut(cylinder(x, y, 4, z - 1, 22), cylinder(x, y, 1.75, z - 1, 28))
        )
        parts["foot_screws"].append(cylinder(x, y, 3, z + 18, 3).fuse(cylinder(x, y, TAP_R, z + 21, 8)))
    _, tool = export(out, "floor_tool", cuts)
    revised = tm.boolean.difference([shell, tool], engine="manifold")
    assert revised.is_volume and revised.body_count == 1
    assert abs(shell.volume - revised.volume - tool.volume * FLOOR / (FLOOR + 0.2)) < 0.1, (
        "floor cuts intersect existing features"
    )
    revised.export(out / "shell.stl")
    colors = [
        (0.55, 0.58, 0.61),
        (0.86, 0.87, 0.81),
        (0.22, 0.78, 0.78),
        (0.6, 0.6, 0.62),
        (0.10, 0.11, 0.12),
        (0.6, 0.6, 0.62),
    ]
    meshes = {"sink": metal, "shell": revised}
    for (key, solids), rgb in zip(parts.items(), colors):
        obj, meshes[key] = export(out, key, solids)
        assembly.add(obj, name=key, color=cq.Color(*rgb))
    assembly.export(str(out / "kit.step"))
    for filename, count in [("sink.step", 1), ("kit.step", 1 + 30 + len(CLAMPS) + 2 * len(FEET))]:
        imported = cq.importers.importStep(str(out / filename))
        assert imported.val().isValid() and len(imported.solids().vals()) == count, filename
    print("CAD exported and reopened", flush=True)
    # Only joining faces shared. Exclude the modeled thread itself by using matching pilot cylinders.
    for i, (key, m) in enumerate(meshes.items()):
        for key2, m2 in list(meshes.items())[:i]:
            if np.any(m.bounds[1] <= m2.bounds[0] + 1e-5) or np.any(m2.bounds[1] <= m.bounds[0] + 1e-5):
                continue
            hit = tm.boolean.intersection([m, m2], engine="manifold")
            assert abs(hit.volume) < 0.002, (key, key2, hit.volume)
    data = read(HERE.parent / "assembly.json")
    rows = data["component_envelopes"] + data["tail_envelopes"]
    lo = np.array([[b[0], b[1], z[0]] for _, b, z in rows])
    hi = np.array([[b[2], b[3], z[1]] for _, b, z in rows])
    for name, x, y, a, b, z, t in boxes:
        hits = np.where(((hi >= [x - a, y - b, z]) & (lo <= [x + a, y + b, t])).all(1))[0]
        assert not len(hits), (name, [rows[k][0] for k in hits])
    installed = [p for p in folder.glob("*.stl") if not p.name.startswith(("r5_", "r6_", "cooling_shell"))]
    assert len(installed) == 33
    other_lo = np.array([[x - a, y - b, z] for _, x, y, a, b, z, t in boxes])
    other_hi = np.array([[x + a, y + b, t] for _, x, y, a, b, z, t in boxes])
    for path in installed:
        tri = triangles(path)
        if tri[:, :, 2].min() > PCB:
            continue
        assert not screen(tri, other_lo, other_hi), path
        if tri[:, :, 2].min() < 0:
            original = tm.load(path)
            assert original.is_volume
            assert abs(tm.boolean.intersection([metal, original], engine="manifold").volume) < 0.001, path
    d["checks"] = dict(
        board_boxes=len(rows),
        installed_meshes=len(installed),
        floor_samples=90,
        min_web_between_new_cuts_mm=round(
            min(a.distance(b) for i, a in enumerate(openings) for b in openings[:i]), 3
        ),
        sink_mass_g=round(sink.Volume() * 0.0027, 1),
        desk_gap_mm=26 - FIN_H,
    )
    assert d["checks"]["min_web_between_new_cuts_mm"] >= 2
    report.write_text(json.dumps(d, indent=2) + "\n")
    print(d["checks"])


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
