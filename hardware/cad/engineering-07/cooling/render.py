"""Underbody study with the same lighting and coordinate system as the S07 studio."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pcb_review_06.render import aim, folder, light, material, res, scene

kit = Path(sys.argv[-1])


def add(root, name, mat, bevel=0):
    bpy.ops.wm.stl_import(filepath=str(root / (name + ".stl")))
    o = bpy.context.object
    o.scale = (0.1, 0.1, -0.1)
    o.location = (-16.9, -9.62, 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        m = o.modifiers.new("Highlight", "BEVEL")
        m.width = bevel * 0.1
        m.segments = 3
        m.limit_method = "ANGLE"
        m.use_clamp_overlap = False
        o.modifiers.new("Normals", "WEIGHTED_NORMAL")


graphite = material("Graphite", (0.044, 0.055, 0.075), 0.45, 0.2)
metal = material("Black anodized alloy", (0.112, 0.141, 0.174), 0.31, 0.8)
rubber = material("Silicone", (0.013, 0.017, 0.021), 0.63)
steel = material("Stainless", (0.43, 0.49, 0.55), 0.35, 0.88)
add(kit, "shell", graphite)
add(kit, "sink", metal, 0.105)
for n, m in [("feet", rubber), ("foot_screws", steel), ("fasteners", steel), ("aln", steel), ("bond", steel)]:
    add(kit, n, m)
for n, m in [
    ("cooling_fans", rubber),
    ("frame", metal),
    ("base_board_heads", steel),
    ("base_rear_panel", graphite),
    ("controls_lid", graphite),
]:
    add(folder / "mesh", n, m)
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -4.65))
bpy.context.object.data.materials.append(material("Studio slate", (0.022, 0.030, 0.043), 0.93))
light((-16, -6, 29), 7200, 23, (1, 0.935, 0.83))
light((18, 4, 21), 3150, 16, (0.8, 0.89, 1))
light((-7, 30, 12), 3700, 21, (0.92, 0.97, 1))
light((4, -28, 11), 3600, 24, (0.78, 0.89, 1))
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.render.threads_mode = "FIXED"
scene.render.threads = 3
scene.render.resolution_y = round(res * 0.64)
bpy.ops.object.camera_add(location=(-26, -68, 61))
cam = scene.camera = bpy.context.object
cam.data.lens = 72
cam.data.clip_end = 300
aim(cam, (-0.5, -0.6, -0.1))
bpy.ops.render.render(write_still=True)
