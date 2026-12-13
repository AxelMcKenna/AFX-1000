"""Blender 4.3 macro views, using the same material channels as the S06 review."""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pcb_review_06.render import aim, back, board, folder, material, res, scene, view

data = json.loads((folder / "codec.json").read_text())
parts = data["parts"]
chip = parts["A_U201"]
cx, cy = chip["center"]
origin = Vector(((cx - 168) * (-0.1 if back else 0.1), (91.95 - cy) * 0.1, 0))

scene.render.threads_mode = "FIXED"
scene.render.threads = 2
scene.render.resolution_y = round(res * (0.58 if view == "mounted" else 0.72))
scene.cycles.max_bounces = 4
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.44
board("codec")

epoxy = material("Graphite encapsulant", (0.025, 0.031, 0.038), 0.48, 0.11)
flake = material("Laser marking", (0.38, 0.415, 0.414), 0.48, 0.21)
pale = material("Datum", (0.66, 0.67, 0.62), 0.53)
dark = material("Index", (0.005, 0.007, 0.012), 0.47)
metal = material("Matte tin", (0.59, 0.62, 0.64), 0.27, 0.88)
ceramic = material("Alumina", (0.61, 0.66, 0.67), 0.5)
ochre = material("Capacitor dielectric", (0.4, 0.206, 0.071), 0.4)
tan = material("Moulded tantalum", (0.75, 0.345, 0.038), 0.44)
plating = material("Drill walls", (0.31, 0.135, 0.057), 0.46, 0.52)
bpy.data.objects["codec laminate"].data.materials[0] = plating


def grain(mat, scale, amount):
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    p = nodes["Principled BSDF"]
    texture = nodes.new("ShaderNodeTexNoise")
    texture.inputs["Scale"].default_value = scale
    texture.inputs["Detail"].default_value = 2
    b = nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = amount
    b.inputs["Distance"].default_value = 0.0006
    link(texture.outputs["Fac"], b.inputs["Height"])
    if p.inputs["Normal"].is_linked:
        link(p.inputs["Normal"].links[0].from_socket, b.inputs["Normal"])
    link(b.outputs[0], p.inputs["Normal"])


grain(epoxy, 320, 0.26)
grain(metal, 85, 0.08)
substrate = bpy.data.objects["codec"].data.materials[0]
grain(substrate, 1180, 0.25)
font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
bold = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def location(x, y, z):
    return origin + Vector(((x - cx) * (-0.1 if back else 0.1), (cy - y) * 0.1, z * 0.1))


def block(x, y, base, w, d, h, mat, r=0.03, angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location(x, y, base + h / 2))
    o = bpy.context.object
    for v in o.data.vertices:
        v.co.x *= w * 0.1
        v.co.y *= d * 0.1
        v.co.z *= h * 0.1
    o.data.materials.append(mat)
    o.rotation_euler.z = angle
    if r:
        m = o.modifiers.new("Fillet", "BEVEL")
        m.width = r * 0.1
        m.segments = 4
        m.harden_normals = True
        o.modifiers.new("Normals", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def label(x, y, z, txt, size, mat, angle=0, strong=False):
    bpy.ops.object.text_add(location=location(x, y, z))
    o = bpy.context.object
    o.data.body = txt
    o.data.font = bold if strong else font
    o.data.size = size * 0.1
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.data.materials.append(mat)
    o.rotation_euler.z = angle
    o.data.extrude = 0.00008


def package():
    # The body and solder are illustrative. Absolute terminal centers come from the placed footprint.
    for n in range(1, 49):
        x, y = chip["pads"][str(n)]
        axis = abs(x - cx) > abs(y - cy)
        dx, dy = (math.copysign(1, x - cx), 0) if axis else (0, math.copysign(1, y - cy))
        angle = 0 if axis else math.pi / 2
        block(x, y, 0.004, 0.81, 0.246, 0.096, metal, 0.045, angle)
        block(x - 0.137 * dx, y - 0.137 * dy, 0.068, 0.422, 0.238, 0.21, metal, 0.024, angle)
        block(x + 0.095 * dx, y + 0.095 * dy, 0.066, 0.20, 0.235, 0.085, metal, 0.04, angle)
    block(cx, cy, 0.098, 7, 7, 0.85, epoxy, 0.063)
    x, y = chip["pads"]["1"]
    dx, dy = math.copysign(2.81, x - cx), math.copysign(2.81, y - cy)
    for radius, z, mat in [(0.254, 0.948, dark), (0.218, 0.950, flake)]:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=80, radius=radius * 0.1, depth=0.0002, location=location(cx + dx, cy + dy, z)
        )
        bpy.context.object.data.materials.append(mat)
    label(cx, cy - 0.91, 0.95, "ES9292QPRO", 1.05, flake, strong=True)
    label(cx, cy + 0.21, 0.95, "A_U201    /    TRIAL", 0.62, flake)
    for i, h in enumerate([0.23, 0.52, 0.35, 0.7, 0.45, 0.3]):
        block(cx - 0.49 + i * 0.195, cy + 1.47, 0.949, 0.105, h, 0.002, flake, 0)


def passives():
    for ref, p in parts.items():
        if p["side"] != ("B" if back else "F") or len(p["pads"]) != 2 or not ref.startswith(("A_C", "A_R")):
            continue
        x, y = p["center"]
        if abs(x - cx) > 16 or abs(y - cy) > 16:
            continue
        a, b = p["pads"]["1"], p["pads"]["2"]
        theta = math.atan2(a[1] - b[1], (b[0] - a[0]) * (-1 if back else 1))
        dx, dy = math.cos(theta) * (-1 if back else 1), -math.sin(theta)
        is_r = ref.startswith("A_R")
        is_t = "tantalum" in p["value"]
        w, d, h = (
            (3.2, 1.6, 1.65)
            if is_t
            else (3.2, 2.5, 1.6)
            if "1210" in p["library_part"]
            else (2, 1.24, 0.47 if is_r else 0.88)
        )
        for sign in [-1, 1]:
            px = x + dx * sign * (w / 2 - 0.16)
            py = y + dy * sign * (w / 2 - 0.16)
            block(px, py, 0.016, 0.77, d + 0.024, 0.154, metal, 0.071, theta)
            block(px, py, 0.054, 0.385, d, h * (0.44 if is_t else 1), metal, 0.06, theta)
        block(
            x,
            y,
            0.11,
            w - 0.42,
            d - 0.06,
            h - 0.06,
            ceramic if is_r else tan if is_t else ochre,
            0.061,
            theta,
        )
        if is_r:
            block(x, y, h + 0.038, w - 0.66, d - 0.075, 0.06, dark, 0.022, theta)
            if p["value"] == "33":
                label(x, y, h + 0.1, "330", 0.58, pale, theta)
        if is_t:
            block(x - dx * 0.81, y - dy * 0.81, h + 0.049, 0.32, d - 0.18, 0.01, epoxy, 0.004, theta)


if view == "mounted":
    package()
    passives()
if back:
    passives()

# Direction and angular size of the studio softboxes are shared across the series.
for loc, energy, size, col in [
    ((-3, -4, 5), 264, 4.0, (1, 0.91, 0.79)),
    ((4, 2, 4), 191, 3.5, (0.72, 0.87, 1)),
    ((-1, 5, 2), 117, 2, (0.84, 1, 0.97)),
]:
    bpy.ops.object.light_add(type="AREA", location=origin + Vector(loc))
    light = bpy.context.object
    light.data.energy = energy
    light.data.color = col
    light.data.shape = "DISK"
    light.data.size = size
    aim(light, origin)
bpy.ops.mesh.primitive_plane_add(size=22, location=origin + Vector((0, 0, -0.196)))
bpy.context.object.data.materials.append(material("Studio slate", (0.009, 0.014, 0.02), 0.93))
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.lens = 72
cam.data.clip_start = 0.01
target = origin + Vector((0, 0, 0.045))
offset = {"mounted": (1.03, -2.28, 3.34), "lands": (0.26, -1.12, 3.76), "back": (0.94, -1.76, 4.94)}[view]
if back:
    target.y += 0.31
elif view == "lands":
    target += Vector((-0.15, -0.105, -0.045))
else:
    target += Vector((-0.08, -0.04, 0))
cam.location = target + Vector(offset)
aim(cam, target)
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = Vector(offset).length
cam.data.dof.aperture_fstop = 2 if view == "mounted" else 4.8
scene.render.use_stamp_note = True
scene.render.stamp_note_text = data["sha256"]
bpy.ops.render.render(write_still=True)

if view == "lands":
    # Project pad corners through the same lens for the offline gallery.
    from bpy_extras.object_utils import world_to_camera_view

    bpy.context.view_layer.update()

    def project(x, y):
        u, v, _ = world_to_camera_view(scene, cam, location(x, y, 0))
        return [round(1000 * u, 3), round(720 * (1 - v), 3)]

    pads = {}
    for n, (x, y) in chip["pads"].items():
        w, h = chip["sizes"][n]
        pads[n] = [project(x + i * w / 2, y + j * h / 2) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    (folder / "codec-pins.json").write_text(
        json.dumps(dict(sha256=data["sha256"], polygons=pads), sort_keys=True) + "\n"
    )
