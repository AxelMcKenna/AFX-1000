"""Blender 4.3 Cycles studio views of the two unpopulated PCB designs."""

import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1 :]
folder, view, res, samples, out = Path(args[0]), args[1], int(args[2]), int(args[3]), args[4]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = samples
scene.cycles.max_bounces = 2
scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling = False
scene.render.resolution_percentage = 100
scene.render.resolution_x = res
scene.render.resolution_y = round(res * (0.58 if "pair" in view else 0.44))
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Softbox")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"]
sky.inputs["Color"].default_value = (0.54, 0.64, 0.79, 1)
sky.inputs["Strength"].default_value = 0.82
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.quality = 97
scene.render.filepath = str(Path(out).resolve())
back = "back" in view


def material(name, color, rough=0.6, metal=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    if name == "Studio slate":
        p.inputs["Specular IOR Level"].default_value = 0.05
    p.inputs["Metallic"].default_value = metal
    return m


def mask(name):
    mat = material(name, (0.005, 0.055, 0.035))
    n, link = mat.node_tree.nodes, mat.node_tree.links.new
    p = n["Principled BSDF"]
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(folder / (name + ("-B.png" if back else "-F.png"))))
    t.image.colorspace_settings.name = "Non-Color"
    t.extension = "EXTEND"
    link(n.new("ShaderNodeTexCoord").outputs["Generated"], t.inputs["Vector"])
    split = n.new("ShaderNodeSeparateColor")
    link(t.outputs[0], split.inputs[0])
    gold, ink, cu = split.outputs[0:3]

    def mix(f, a, b):
        m = n.new("ShaderNodeMixRGB")
        link(f, m.inputs[0])
        for i, val in enumerate([a, b], 1):
            if isinstance(val, tuple):
                m.inputs[i].default_value = (*val, 1)
            else:
                link(val, m.inputs[i])
        return m.outputs[0]

    base = mix(cu, (0.004, 0.042, 0.034), (0.013, 0.163, 0.097))
    inked = mix(ink, base, (0.96, 0.98, 0.89))
    link(mix(gold, inked, (0.93, 0.51, 0.124)), p.inputs["Base Color"])
    link(gold, p.inputs["Metallic"])
    link(mix(gold, (0.41,) * 3, (0.255,) * 3), p.inputs["Roughness"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.0035
    link(mix(ink, cu, (1.0,) * 3), bump.inputs["Height"])
    link(bump.outputs["Normal"], p.inputs["Normal"])
    return mat


def obj(name, vert, polys, mat):
    geom = bpy.data.meshes.new(name)
    geom.from_pydata(vert.tolist(), [], polys.tolist())
    geom.update()
    o = bpy.data.objects.new(name, geom)
    scene.collection.objects.link(o)
    geom.materials.append(mat)
    return o


def board(name):
    mesh = np.load(folder / (name + ".npz"))
    # Candidate renders carry their source digests in JPEG metadata.
    metadata = folder / f"{name}.json"
    if name in ("signal", "power") and metadata.is_file():
        digest = json.loads(metadata.read_text())["sha256"]
        scene.render.use_stamp_note = True
        scene.render.stamp_note_text += f"{name}={digest} "
    h = float(mesh["thickness"]) * 0.1
    x0, y0, x1, y1 = mesh["bounds"]

    def project(a):
        a = a.copy()
        a[..., 0] = ((x0 + x1 - a[..., 0] if back else a[..., 0]) - 168) * 0.1
        if back:
            a[..., 0] += (336 - x0 - x1) * 0.1
        a[..., 1] = (91.95 - a[..., 1]) * 0.1
        return a

    plane = project(mesh["faces"]).reshape(-1, 2)
    verts = np.column_stack([plane, np.zeros(len(plane))])
    tri = np.arange(len(plane)).reshape(-1, 3)
    obj(name, verts, tri if back else tri[:, ::-1], mask(name))
    walls = project(mesh["walls"])
    side = np.column_stack([walls[:, [0, 1, 1, 0]].reshape(-1, 2), np.tile([0, 0, -h, -h], len(walls))])
    obj(
        name + " laminate",
        side,
        np.arange(len(side)).reshape(-1, 4),
        material(name + " FR4", (0.148, 0.088, 0.036), 0.57),
    )


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def light(loc, power, size, rgb):
    bpy.ops.object.light_add(type="AREA", location=loc)
    a = bpy.context.object
    a.data.energy = power
    a.data.color = rgb
    a.data.shape = "DISK"
    a.data.size = size
    aim(a, (0, 0, 0))


if __name__ == "__main__":
    if "pair" in view:
        board("power")
    board("signal")
    bpy.ops.mesh.primitive_plane_add(size=220, location=(0, 0, -0.245))
    bpy.context.object.data.materials.append(material("Studio slate", (0.022, 0.030, 0.043), 0.93))
    light((-16, -6, 29), 7200, 23, (1, 0.935, 0.83))
    light((18, 4, 21), 3150, 16, (0.80, 0.89, 1))
    light((-7, 30, 12), 3700, 21, (0.92, 0.97, 1))
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.lens = 69
    cam.data.clip_end = 260
    if "pair" in view:
        cam.location = (-4.15, -40, 63)
        aim(cam, (0, -1.55, 0))
    else:
        cam.location = (5, -33, 52)
        aim(cam, (-0.4, 1.58, 0))
    if "detail" in view:
        scene.render.resolution_y = round(res * 0.63)
        # Targets are in the projected board plane, in centimetres.
        center, distance = {
            "detail": ((5.0, 2.15), 1),
            "pairbackdetail": ((-6.6, -5.1), 1),
            "s07detail": ((-7.6, 1.995), 0.56),
            "pairbackdetail07": ((-4.65, -4.4), 1.12),
        }[view]
        target = Vector((*center, 0))
        offset = Vector((-3.1, -7.0, 10.8) if back else (4.4, -11, 14))
        cam.location = target + offset * distance
        aim(cam, target)
    bpy.ops.render.render(write_still=True)
