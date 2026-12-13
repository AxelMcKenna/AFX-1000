"""Cycles studio views from the T4 CAD build. Coordinates are in millimetres."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from pcb_review_06.render import aim, folder, light, material, res, scene, view

kit = Path(sys.argv[-1])
if view not in ("fins", "exploded", "contacts"):
    raise ValueError(view)
underside = view != "contacts"
sign = -1 if underside else 1
if (kit / "layout.json").read_bytes() != (Path(__file__).parent / "cad/layout.json").read_bytes():
    raise ValueError("Expected T4 post geometry")


def add(name, mat, bevel=0, lift=0, root=kit):
    bpy.ops.wm.stl_import(filepath=str(root / (name + ".stl")))
    o = bpy.context.object
    # Invert both Y and Z between the two views to preserve handedness.
    o.scale = (0.1, -0.1 * sign, 0.1 * sign)
    o.location = (-16.9, 9.8 * sign, lift * 0.1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        modifier = o.modifiers.new("Edge highlights", "BEVEL")
        modifier.width = bevel * 0.1
        modifier.segments = 3
        modifier.limit_method = "ANGLE"
        modifier.use_clamp_overlap = False
        o.modifiers.new("Normals", "WEIGHTED_NORMAL")


metal = material("Anodized aluminium", (0.129, 0.165, 0.205), 0.33, 0.78)
ceramic = material("Aluminium nitride", (0.74, 0.73, 0.66), 0.51)
gel = material("Insulating gel", (0.045, 0.56, 0.52), 0.37)
bond = material("Adhesive", (0.23, 0.26, 0.27), 0.5)
rubber = material("Silicone", (0.016, 0.021, 0.025), 0.62)
steel = material("Stainless", (0.45, 0.5, 0.56), 0.32, 0.83)
graphite = material("Graphite", (0.044, 0.055, 0.075), 0.46, 0.24)

lift = 64 if view == "exploded" else 0
add("sink", metal, 0.09 if underside else 0, lift)
if view != "fins":
    add("aln", ceramic, 0.032, lift)
    add("interface", gel, 0.015, lift)
    add("bond", bond, 0, lift)
if view == "exploded":
    add("shell", graphite)
    add("feet", rubber, 0.18, 104)
    add("foot_screws", steel, 0, 104)
    for name, mat in [
        ("cooling_fans", rubber),
        ("frame", metal),
        ("base_rear_panel", graphite),
        ("controls_lid", graphite),
    ]:
        add(name, mat, root=folder / "mesh")

floor = {"exploded": -4.65, "fins": -0.006, "contacts": -2.15}[view]
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, floor))
bpy.context.object.data.materials.append(material("Studio slate", (0.022, 0.03, 0.043), 0.93))

light((-18, -6, 28), 8100, 22, (1, 0.91, 0.8))
light((19, 3, 23), 3750, 14, (0.78, 0.9, 1))
light((-8, 27, 10), 800 if view == "contacts" else 5300, 18, (0.85, 0.94, 1))
light((1, -27, 12), 3400, 22, (0.77, 0.86, 1))
light((26, 10, 6), 1900, 9, (0.68, 0.84, 1))
if underside:
    light((16, -27, 5), 4400, 15, (0.93, 0.97, 1))
    light((-22, -28, 5), 4900, 12, (0.74, 0.87, 1))
    light((7, 6, 29), 7700, 15, (0.9, 0.94, 1))
    scene.view_settings.exposure = 0.38
else:
    scene.view_settings.exposure = -0.45
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.render.threads_mode = "FIXED"
scene.render.threads = 4
scene.render.resolution_y = round(res * (0.55 if view == "fins" else 0.68))

target, offset, lens = {
    "fins": ((0.45, -0.6, 0.44), (31, -60, 38), 74),
    "exploded": ((-0.5, -0.8, 3.0), (-30, -85, 43), 74),
    "contacts": ((1.87, -3.26, 0.37), (2.3, -6.6, 4.5), 80),
}[view]
bpy.ops.object.camera_add(location=Vector(target) + Vector(offset))
cam = scene.camera = bpy.context.object
cam.data.lens = lens
cam.data.clip_end = 300
aim(cam, target)
bpy.ops.render.render(write_still=True)
