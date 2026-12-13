"""Optional removable flow deflector and fan seating strips, in installed coordinates."""

import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import shapely as sh
import trimesh as tm
from build import block, export, screen
from design import HERE, read


def build_air(folder, out):
    # Chute facing the power fan. Keep the left side open for P_J104.
    ramp = (
        cq.Workplane("XZ", origin=(0, 142, 0))
        .polyline([(173.5, 30), (189.5, 18), (189.5, 19.5), (173.5, 31.5)])
        .close()
        .extrude(25)
        .val()
    )
    wall = (
        cq.Workplane("XZ", origin=(0, 142, 0))
        .polyline([(173.5, 30), (189.5, 18), (189.5, 41.7), (173.5, 41.7)])
        .close()
        .extrude(1.2)
        .val()
    )
    flange = block(181.5, 144.4, 16, 7.2, 40.5, 1.2)
    vane = ramp.fuse(wall, flange).clean()
    assert len(vane.Solids()) == 1
    tape = block(181.5, 145.5, 15, 4.6, 41.7, 0.5)
    # Installed perimeter gasket bears on the pod seat, outside the impeller and captive nuts.
    rings = []
    for cy in (45, 145):
        face = block(-3.25, cy, 0.5, 40, 2.8, 40)

        def bore(y, z, r):
            return cq.Solid.makeCylinder(r, 1, (-3.75, y, z), (1, 0, 0))

        cuts = [bore(cy, 22.8, 18.2)]
        cuts.extend(block(-3.25, y, 1, 10, z - 5, 10) for y in (cy - 16, cy + 16) for z in (6.8, 38.8))
        rim = face.cut(*cuts)
        assert len(rim.Solids()) == 4
        rings.extend(rim.Solids())
    # SEMITEC 203AT-2 body limits. Leads, insulation and harness require physical review.
    seats = [("P_U20", 177.6, 136.5), ("P_U101", 196.5, 122.5)]
    sensors = [block(x, y, 3.7, 4.0, 11.51, 2.4) for _, x, y in seats]
    pads = [block(x, y, 2.8, 3.0, 11.26, 0.25) for _, x, y in seats]
    parts = {
        "ntc_envelopes": sensors,
        "sensor_bond": pads,
        "vane": [vane],
        "mount_film": [tape],
        "fan_gaskets": rings,
    }
    solids = {}
    assembly = cq.Assembly(name="air_trial")
    for name, pieces in parts.items():
        obj, solids[name] = export(out, name, pieces)
        assembly.add(obj, name=name)
    assembly.export(str(out / "air.step"))
    imported = cq.importers.importStep(str(out / "air.step"))
    assert imported.val().isValid() and len(imported.solids().vals()) == 14
    guide = tm.load(folder / "controls_guide.stl").triangles
    plane = guide[(np.abs(guide[:, :, 2] - 42.2) < 0.0001).all(1)]
    contact = sh.union_all(sh.polygons(plane[:, :, :2]))
    assert contact.covers(sh.box(174, 143.2, 189, 147.8)), "adhesive landing"
    data = read(HERE.parent / "assembly.json")
    # 1 mm space around the assembly, larger than the solids themselves.
    rows = data["component_envelopes"] + data["tail_envelopes"]
    for target, x, y in seats:
        for ref, (a, b, c, d), (z, t) in rows:
            if ref == target:
                assert abs(t - 11.26) < 0.001 and a < x - 1.4 < x + 1.4 < c and b < y - 1.5 < y + 1.5 < d
            else:
                assert c < x - 1.95 or a > x + 1.95 or d < y - 2.1 or b > y + 2.1 or t < 11.41 or z > 14.01, (
                    ref
                )
    for ref, (a, b, c, d), (z, t) in rows:
        assert c < 172.5 or a > 190.5 or d < 116 or b > 149 or (b > 143 and t < 39.5) or t < 17 or z > 43.2, (
            ref
        )
    installed = [p for p in folder.glob("*.stl") if not p.name.startswith(("r5_", "r6_"))]
    assert len(installed) == 34
    for path in installed:
        mesh = tm.load(path)
        for name, part in solids.items():
            if np.any(part.bounds[1] <= mesh.bounds[0] + 1e-5) or np.any(
                part.bounds[0] >= mesh.bounds[1] - 1e-5
            ):
                continue
            if not screen(mesh.triangles, part.bounds[0:1], part.bounds[1:2]):
                continue
            vol = tm.boolean.intersection([mesh, part], engine="manifold", check_volume=False)
            assert abs(vol.volume) < 0.001, (name, path, vol.volume)
    print("Airflow parts checked against", len(installed), "meshes and", len(rows), "board envelopes")


if __name__ == "__main__":
    build_air(Path(sys.argv[1]), Path(sys.argv[2]))
