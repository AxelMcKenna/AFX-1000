"""Render the C10 mechanical and KiCad exports in Blender 5.3. See GALLERY.md."""

import json
import os
import sys
from math import atan2, cos, pi, radians, sin
from pathlib import Path

import bpy  # isort: split

# The standalone bpy package registers bmesh and mathutils on import.
import bmesh
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1 :]
tmp = Path(args[0]).resolve()
root = Path(__file__).resolve().parent
pos = json.loads((tmp / "positions.json").read_text())
dest = Path(os.environ.get("STUDIO_OUT", root / "renders"))
dest.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.render.threads_mode = "FIXED"
scene.render.threads = 4
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.max_bounces = 1
scene.cycles.diffuse_bounces = 0
scene.cycles.glossy_bounces = 1
scene.cycles.use_adaptive_sampling = True
scene.cycles.sample_clamp_indirect = 2
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Studio")
scene.world.use_nodes = True
world = scene.world.node_tree.nodes.get("Background")
world.inputs[0].default_value = (0.48, 0.59, 0.78, 1)
world.inputs[1].default_value = 0.46


def mat(name, rgb, rough=0.42, metal=0, emit=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        m.cycles.emission_sampling = "NONE"
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def texture(name, path):
    m = mat(name, (1, 1, 1), 0.45, 0.08)
    t = m.node_tree
    img = t.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(str(path))
    t.links.new(img.outputs["Color"], t.nodes["Principled BSDF"].inputs["Base Color"])
    return m


black = mat("Graphite", (0.018, 0.024, 0.033), 0.38, 0.17)
rubber = mat("Satin black", (0.011, 0.015, 0.019), 0.5)
key = mat("Keycap", (0.068, 0.087, 0.11), 0.41)
metal = mat("Brushed steel", (0.37, 0.43, 0.51), 0.31, 0.83)
gold = mat("Brass", (0.75, 0.4, 0.068), 0.31, 0.78)
orange = mat("Lever", (0.97, 0.23, 0.025), 0.34)
white = mat("Ink", (0.8, 0.86, 0.9))
dark = mat("Recess", (0.003, 0.004, 0.007))
led = mat("Amber", (1, 0.28, 0.026), 0.21, 0.08, 4)
unlit = mat("Off", (0.118, 0.045, 0.014), 0.24, 0.3)
red = mat("Digits", (1, 0.058, 0.009), 0.28, 0, 4)
green = mat("FR4", (0.013, 0.095, 0.058))
blue = mat("Blue", (0.02, 0.096, 0.185))
tan = mat("Ceramic", (0.48, 0.28, 0.105))
floor = mat("Sweep", (0.021, 0.033, 0.053), 0.64)
art = texture("Legends", tmp / "panel.png")
# Work in millimetres from the rear left. Y increases towards the player.
meshes = {}


def primitive(kind):
    if kind in meshes:
        return meshes[kind]
    if isinstance(kind, str) and kind != "box":
        bpy.ops.wm.stl_import(filepath=str(tmp / (kind + ".stl")))
        obj = bpy.context.object
        mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
    else:
        mesh = bpy.data.meshes.new(str(kind))
        b = bmesh.new()
        if kind == "box":
            bmesh.ops.create_cube(b, size=1)
        else:
            bmesh.ops.create_cone(
                b, cap_ends=True, cap_tris=False, segments=kind, radius1=0.5, radius2=0.5, depth=1
            )
        b.to_mesh(mesh)
        b.free()
        if kind != "box":
            for f in mesh.polygons:
                f.use_smooth = abs(f.normal.z) < 0.1
    meshes[kind] = mesh
    return mesh


groups = {}
group = "base"


def solid(kind, x, y, z, m, size=(1, 1, 1), bevel=0, angle=0):
    mesh = primitive(kind)
    obj = bpy.data.objects.new(str(kind), mesh)
    scene.collection.objects.link(obj)
    groups.setdefault(group, []).append(obj)
    obj.location = (x, -y, z)
    obj.scale = size
    obj.rotation_euler[2] = radians(angle)
    if not mesh.materials:
        mesh.materials.append(m)
    obj.material_slots[0].link = "OBJECT"
    obj.material_slots[0].material = m
    if bevel:
        obj.data = mesh.copy()
        for v in obj.data.vertices:
            for i in range(3):
                v.co[i] *= size[i]
        obj.scale = (1, 1, 1)
        b = obj.modifiers.new("Edge", "BEVEL")
        b.width = bevel
        b.segments = 3
        b.harden_normals = True
    return obj


def box(x, y, z, w, h, d, m, b=0, angle=0):
    return solid("box", x, y, z, m, (w, h, d), b, angle)


def cyl(x, y, z, d, h, m, b=0, n=36):
    return solid(n, x, y, z, m, (d, d, h), b)


def plane(x, y, z, w, h, m):
    me = bpy.data.meshes.new("Print")
    me.from_pydata(
        [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]
    )
    uv = me.uv_layers.new()
    for i, p in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = p
    o = bpy.data.objects.new("Surface", me)
    scene.collection.objects.link(o)
    o.location = (x, -y, z)
    o.data.materials.append(m)
    groups.setdefault(group, []).append(o)
    return o


def label(x, y, z, text, size, m, angle=0):
    data = bpy.data.curves.new("Legend", "FONT")
    data.body = text
    data.size = size
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.materials.append(m)
    obj = bpy.data.objects.new("Type", data)
    scene.collection.objects.link(obj)
    obj.location = (x, -y, z)
    obj.rotation_euler.z = radians(angle)
    groups.setdefault(group, []).append(obj)


def lamp(x, y, z, energy, size, color):
    l = bpy.data.lights.new("Softbox", "AREA")
    l.energy = energy
    l.shape = "DISK"
    l.size = size
    l.color = color
    obj = bpy.data.objects.new("Softbox", l)
    scene.collection.objects.link(obj)
    obj.location = (x, -y, z)
    obj.rotation_euler = (Vector((167, -78, 22)) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return l


lights = [
    lamp(66, 97, 440, 1970000, 285, (1, 0.94, 0.84)),
    lamp(399, 220, 237, 1130000, 225, (0.65, 0.82, 1)),
    lamp(46, -240, 118, 575000, 189, (0.76, 0.87, 1)),
]
powers = [l.energy for l in lights]
cam = bpy.data.cameras.new("Camera")
camera = bpy.data.objects.new("Camera", cam)
scene.collection.objects.link(camera)
scene.camera = camera
cam.clip_end = 5000
cam.clip_start = 0.1
cam.type = "ORTHO"
group = "floor"
box(167, 78, -7, 3600, 3600, 10, floor)
group = "base"
for side in "LR":
    solid("base" + side, 0, 157, 0, black)
for x in (16, 318):
    for y in (15, 142):
        cyl(x, y, -1, 15, 2, rubber, 0.6)
solid("splice", 186, 54, 2.4, black)
group = "lid"
for side, z in [("L", 31), ("R", 31)]:
    obj = solid("lid" + side, 0, 157, z, black)
    # Project the real 1:1 adhesive mask only on the top skin.
    me = obj.data
    me.materials.append(art)
    uv = me.uv_layers.new()
    for face in me.polygons:
        if face.normal.z > 0.999 and abs(face.center.z + z - 41) < 0.01:
            face.material_index = 1
            for j in face.loop_indices:
                v = me.vertices[me.loops[j].vertex_index].co
                uv.data[j].uv = (v.x / 334, v.y / 157)
group = "strip"
# Continuous printed film on the eight solder-mask-covered electrodes.
strip_ink = mat("Film ink", (0.81, 0.92, 0.91), 0.5, 0, 0.46)
film = mat("Touch film", (0.055, 0.084, 0.114), 0.42, 0, 0.25)
box(109, 135, 31.08, 75.96, 16.96, 0.16, dark)
for i in range(8):
    x = 77.5 + 9 * i
    box(x, 135, 31.18, 8, 13, 0.06, film, 0.026)
    label(x, 135, 31.22, pos["beats"][i], 3.05, strip_ink)
group = "lid"
for x, y in pos["screws"]:
    cyl(x, y, 41.54, 5.9, 1.1, key, 0.24)
    cyl(x, y, 42.1, 2.9, 0.1, dark, n=6)
group = "caps"
for i, (x, y) in enumerate(pos["pots"]):
    big = 2 <= i <= 5
    solid("dial" if big else "knob", x, y, 42, rubber, bevel=0.17)
    box(x, y - (8.7 if big else 6.15), 55.97, 1.14, 11.36 if big else 6.38, 0.18, white, 0.06)
for i, (x, y) in enumerate(pos["keys"]):
    solid("keycap", x, y, 36, key, bevel=0.16)
    cyl(x, y, 44.54, 8.5, 0.09, white if i >= 13 else key)
    if pos["cap_text"][i]:
        label(x, y, 44.61, pos["cap_text"][i].replace("−", "-"), 3.35, dark if i >= 13 else white)
for i, (x, y, *_) in enumerate(pos["slides"]):
    w, h = pos["slots"][i]
    box(x, y, 38.4, w, h, 0.25, dark)
    x += 1 if i != 3 else 0
    solid("dry" if i == 2 else "slide", x, y, 34.9 if i == 2 else 36.45, key, bevel=0.10)
    box(x, y, 44.32 if i != 2 else 44.17, 0.55, 3.1, 0.12, orange, 0.045)
solid("lever", 292, 78, 36.8, orange, bevel=0.22, angle=pos["leverLimit"])
group = "lens"
# Illustrate the light at the mouth of each printed light well.
for i, (x, y) in enumerate(pos["leds"]):
    on = i in (1, 10, 14, 17, 20, 21, 65, 69, 70) or 25 <= i < 40 or 45 <= i < 57
    cyl(x, y, 40.88, 2.63, 0.3, led if on else unlit, 0.10)
group = "panel"
for (x, y), value in zip(pos["digits"], ["bc", "abged", "abcdefg"]):
    box(x, y, 35.0, 12.6, 19, 8.0, dark, 0.18)
    for seg, dx, dy in [
        ("a", 0, -7),
        ("b", 4, -3.5),
        ("c", 4, 3.5),
        ("d", 0, 7),
        ("e", -4, 3.5),
        ("f", -4, -3.5),
        ("g", 0, 0),
    ]:
        box(
            x + dx,
            y + dy,
            39.12,
            1.45 if dx else 7.35,
            6.1 if dx else 1.36,
            0.2,
            red if seg in value else key,
            0.09,
        )
    cyl(x + 5.45, y + 7.2, 39.12, 1, 0.15, key)


def render(name, show, center, eye, width, ratio=1.7, night=False):
    for g, objs in groups.items():
        for o in objs:
            o.hide_render = g not in show
            o.location.z = o.get("z0", o.location.z) + show.get(g, 0)
            o["z0"] = o.location.z - show.get(g, 0)
    point = Vector((center[0], -center[1], center[2]))
    camera.location = point + Vector(eye)
    camera.rotation_euler = (point - camera.location).to_track_quat("-Z", "Y").to_euler()
    cam.ortho_scale = width
    for l, p in zip(lights, powers):
        l.energy = p * (0.22 if night else 1)
    world.inputs[1].default_value = 0.10 if night else (1.12 if name == "exploded" else 0.46)
    scale = float(os.getenv("STUDIO_SCALE", "1.12" if name in ("complete", "exploded") else "1"))
    samples = {"complete": 14, "lights": 9, "ports": 9, "sampler": 9, "scene": 9, "copper": 4}
    scene.cycles.samples = int(os.getenv("STUDIO_SAMPLES", samples.get(name, 7)))
    scene.render.resolution_x = round(2150 * scale)
    scene.render.resolution_y = round(2150 * scale / ratio)
    scene.render.filepath = str(dest / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)


show = dict(floor=0, base=0, lid=0, caps=0, panel=0, strip=0, lens=0)


# Return band wraps the printed peg and the moving post.
def line3(name, coords, radius, m, loop=False):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.bevel_resolution = 3
    sp = data.splines.new("POLY")
    sp.points.add(len(coords) - 1)
    for p, (x, y, z) in zip(sp.points, coords):
        p.co = (x, -y, z, 1)
    sp.use_cyclic_u = loop
    data.materials.append(m)
    o = bpy.data.objects.new(name, data)
    scene.collection.objects.link(o)
    groups.setdefault(group, []).append(o)


group = "caps"
band = []
ax, ay = pos["springAnchor"]
limit = radians(pos["leverLimit"])
mx, my = 292 + pos["springRadius"] * cos(limit), 78 - pos["springRadius"] * sin(limit)
direction = atan2(my - ay, mx - ax)
for x, y, a in [(ax, ay, direction + pi / 2), (mx, my, direction - pi / 2)]:
    for i in range(17):
        t = a + i * pi / 16
        band.append((x + 2.35 * cos(t), y + 2.35 * sin(t), 47.18))
group = "band"
show["band"] = 0
line3("Elastic", band, 0.45, rubber, True)
group = "ports"


def jack(x, m):
    box(x, 8, 15, 10, 10, 13, dark, 0.45)
    for y, d, h, b in [
        (1, 9, 5, black),
        (-2.5, 8.4, 7, metal),
        (-6.1, 6.99, 0.43, m),
        (-6.44, 3.9, 0.4, dark),
    ]:
        cyl(x, y, 20, d, h, b, 0.13).rotation_euler.x = pi / 2


for i, x in enumerate([235, 259, 294, 318]):
    jack(x, white if i % 2 == 0 else mat("Right" + str(i), (0.52, 0.023, 0.012)))
for x in [31, 162]:
    box(x, 4.25, 20, 13, 9, 7, black, 0.45)
    box(x, -0.45, 20, 10, 1, 4.6, metal, 0.36)
    box(x, -1, 20, 9.25, 0.3, 3.6, dark, 0.14)
    box(x, -1.18, 20, 6.9, 0.36, 0.75, rubber, 0.15)
box(59, 1, 20, 14.3, 6, 10, black, 0.6)
box(59, -2.75, 20, 10, 3.5, 7.4, key, 0.71)
box(56, -4.53, 20, 0.46, 0.1, 2.9, white)
show["ports"] = 0


def products():
    if "complete" in args:
        render("complete", show, (167, 79, 25), (-104, -369, 554), 399, 1.64)
    if "lights" in args:
        render("lights", show, (167, 79, 28), (27, -140, 700), 383, 1.53, True)
    if "ports" in args:
        render("ports", show, (167, 64, 25), (52, 670, 165), 385, 2.68)
    if "scene" in args:
        render("scene", show, (257, 78, 44), (100, -307, 465), 182, 1.32)
    if "sampler" in args:
        render("sampler", show, (95, 105, 43), (-80, -225, 541), 214, 1.63)


products()


# The KiCad camera looks straight at each face. Bottom uses a left/right flip,
# just like the assembly guide (USB still points to the far edge).
def face(name, side, x, y, z, w, h):
    image = texture(name + side, tmp / f"{name}-{side}.png")
    tree = image.node_tree
    shader = tree.nodes["Principled BSDF"]
    shader.inputs["Specular IOR Level"].default_value = 0.12
    tree.links.new(tree.nodes["Image Texture"].outputs["Alpha"], shader.inputs["Alpha"])
    plane(x, y, z + 0.012, w, h, image)


def board(name, x0, y0, z):
    global group
    group = name
    if name == "deck":
        solid("board", 0, 0, z, green).rotation_euler.x = pi
        face(name, "top", 167, 78.5, z, 326, 149)
        group = "reverse"
        solid("board", 334, 0, 29.4, green, angle=180)
        face(name, "bottom", 167, 78.5, z, 326, 149)
    else:
        box(x0 + 50, y0 + 50, z - 0.8, 100, 100, 1.6, green, 0.1)
        face(name, "top", x0 + 50, y0 + 50, z, 100, 100)
    group = name + "Parts"
    for ref, value, fp, (cx, cy), angle, pads in json.loads((tmp / (name + ".json")).read_text()):
        x, y = cx + x0, cy + y0
        pts = [(a + x0, b + y0) for a, b in pads]
        if name == "deck":
            if ref.startswith(("J", "A", "H", "E", "DS")):
                continue
            if fp == "RK09K":
                x += 7
                y += 2.5
                box(x, y, z + 3.4, 9.8, 10.7, 6.8, black, 0.36)
                for u, v in pts:
                    box(u, v, z + 0.6, 1.15, 1.5, 1.2, metal, 0.2)
                box(x, y, z + 6.9, 9.6, 10.5, 0.55, metal, 0.23)
                cyl(x, y, z + 8.25, 7, 2.4, metal, 0.14)
                cyl(x, y, z + 14.35, 5.95, 10.4, rubber, 0.15)
                box(x, y - 1.4, z + 19.55, 0.6, 2.4, 0.06, metal, 0.02)
                continue
            if fp.startswith("KH_"):
                box(x, y, z + 1.65, 6, 6, 3.3, rubber, 0.22)
                box(x, y, z + 3.41, 5.93, 5.93, 0.3, metal, 0.13)
                cyl(x, y, z + 4.25, 3.5, 1.5, key, 0.15)
                for u, v in pts:
                    box(u, v, z + 0.18, 2.3, 0.8, 0.35, metal, 0.09)
                    cyl(x + (u - x) * 0.57, v, z + 3.6, 0.71, 0.18, black, 0.05)
                continue
            if ref.startswith("S"):
                _, _, w, h, *_ = pos["slides"][int(ref[1:]) - 30]
                height = 3.9 if ref == "S32" else 3.45
                box(x, y, z + height / 2, w, h, height, metal, 0.2)
                box(x, y, z + height, w - 3, 2.4, 0.12, dark, 0.05)
                box(x + (ref != "S33"), y, z + height + 1, 2, 2, 2, black, 0.13)
                continue
            if fp.startswith("LED"):
                box(x, y, z + 0.35, 2, 1.25, 0.7, white, 0.13)
                box(x, y, z + 0.69, 1.25, 1.02, 0.32, orange, 0.15)
                for u, v in pts:
                    box(u, v, z + 0.17, 0.6, 1.24, 0.33, metal, 0.08)
                continue
            if fp.startswith("QFN"):
                box(x, y, z + 0.46, 3, 3, 0.9, rubber, 0.07)
                label(x, y, z + 0.93, "121", 0.83, metal)
                continue
        if fp.startswith("PinHeader"):
            for u, v in pts:
                box(u, v, z + 1.23, 2.49, 2.49, 2.45, rubber, 0.18)
                box(u, v, z + 4.05, 0.62, 0.62, 8.1, gold, 0.052)
        elif fp.startswith("CP_Radial"):
            x, y = [sum(t) / len(t) for t in zip(*pts)]
            d, h = (6.3, 11.5) if "D6.3" in fp else (5, 10)
            cyl(x, y, z + h / 2, d, h, black, 0.23)
            cyl(x, y, z + h, d - 0.68, 0.09, metal)
            for a in (30, 150):
                box(x, y, z + h + 0.067, d * 0.69, 0.095, 0.04, key, angle=a)
        elif ref[0] == "K":
            x, y = [sum(t) / len(t) for t in zip(*pts)]
            w, h, k = (9.9, 20.4, 10.1) if ref == "K1" else (6.5, 10, 5.2)
            box(x, y, z + k / 2, w, h, k, black if ref == "K1" else white, 0.32)
            label(
                x,
                y,
                z + k + 0.03,
                "G5V-2" if ref == "K1" else "G6K",
                1.75,
                white if ref == "K1" else black,
                90,
            )
            for u, v in pts:
                box(u, v, z + 0.26, 1, 0.51, 0.52, metal)
        elif fp.startswith("VQFN"):
            box(x, y, z + 0.49, 5, 5, 0.9, black, 0.085)
            cyl(x - 1.77, y - 1.77, z + 0.945, 0.36, 0.018, metal)
            label(x, y, z + 0.95, "5866", 0.86, white)
        elif fp.startswith(("SOIC", "TSSOP", "SOT", "Texas", "R_Array")):
            w, h, d = (3.9, 9.9, 1.68) if len(pts) == 16 else (3.9, 4.9, 1.57)
            if "TSSOP" in fp:
                w, h, d = (4.4, 5, 1.1) if len(pts) == 14 else (3, 3, 1.1)
            if "SOT" in fp:
                w, h, d = 1.6, 2.9, 1.1
            if "Array" in fp:
                w, h, d = 1.52, 3.2, 0.6
            box(x, y, z + 0.12 + d / 2, w, h, d, rubber, 0.075, angle)
            for u, v in pts:
                length = max(0.47, 2 * abs(u - x) - w + 0.22)
                box(u, v, z + 0.19, length, 0.38 if fp.startswith("SOIC") else 0.24, 0.31, metal)
            if ref[0] == "U":
                cyl(x - w * 0.33, y - h * 0.36, z + 0.135 + d, 0.24, 0.03, key)
                if w > 2.8:
                    label(x, y, z + 0.14 + d, "HC165" if len(pts) == 16 else value[:7], 0.79, metal, 90)
        else:
            w, h, d = 1.6, 0.8, 0.55
            if "0805" in fp:
                w, h, d = 2, 1.25, 0.9
            if "1206" in fp or "SOD" in fp:
                w, h, d = 3.2, 1.6, 1.1
            if "SMA" in fp:
                w, h, d = 4.5, 2.6, 2.1
            box(x, y, z + 0.03 + d / 2, w, h, d, tan if ref[0] == "C" else black, angle=angle)
            for u, v in pts:
                box(u, v, z + d * 0.46, 0.44, h, d * 0.92, metal, angle=angle)
    if name == "insert":
        for dx in [4, 96]:
            for dy in [4, 96]:
                cyl(x0 + dx, y0 + dy, z + 0.65, 5.5, 1.3, metal, 0.23)
                cyl(x0 + dx, y0 + dy, z + 1.32, 2.59, 0.1, dark, n=6)


def header(pts):
    # XH socket surrounds illustrated without the mating cable.
    x, y = [sum(t) / len(t) for t in zip(*pts)]
    vertical = pts[0][0] == pts[-1][0]
    length = 2.5 * (len(pts) - 1) + 4.9

    def wall(dx, dy, h, w, d, t):
        if vertical:
            dx, dy, w, d = dy, -dx, d, w
        box(x + dx, y + dy, 31 + h, w, d, t, ivory, 0.1)

    wall(0, 0, 0.93, length, 5.75, 1.86)
    wall(0, -2.54, 4.23, length, 0.71, 5.55)
    for sign in (-1, 1):
        wall(sign * (length / 2 - 0.4), 0, 4.4, 0.8, 5.75, 6.1)
        wall(sign * (length / 2 - 1.25), 2.54, 4.54, 2.5, 0.69, 5.42)
    wall(0, 2.54, 3.25, length, 0.69, 3)
    wall(0, 2.77, 4.87, length - 3, 0.84, 0.49)
    for u, v in pts:
        box(u, v, 35.05, 0.64, 0.64, 4.45, metal, 0.084)


ivory = mat("Nylon", (0.86, 0.82, 0.69), 0.36)


def underside():
    global group
    group = "headers"
    for ref, _, fp, _, _, pads in json.loads((tmp / "deck.json").read_text()):
        pts = [(334 - u, v) for u, v in pads]
        if ref.startswith("J"):
            header(pts)
        elif ref == "A1":
            x, y = [sum(t) / len(t) for t in zip(*pts)]
            for dx in (-7.62, 7.62):
                box(x + dx, y, 35.23, 2.49, 50.8, 8.46, rubber, 0.17)
                box(x + dx, y, 40.43, 2.49, 50.8, 1.94, black, 0.14)
            box(x, y, 42.2, 18, 52, 1.6, blue, 0.41)
            for u, v in pts:
                cyl(u, v, 43.04, 1.83, 0.12, gold)
                cyl(u, v, 43.25, 1.35, 0.43, metal, 0.16)
                box(u, v, 43.63, 0.65, 0.65, 0.58, metal, 0.08)
            box(x, y - 23, 44.17, 8.9, 7, 2.3, metal, 0.42)
            box(x, y - 26.56, 44.17, 7.99, 0.15, 1.81, dark, 0.06)
            box(x, y - 26.66, 44.17, 5.71, 0.12, 0.42, black)
            box(x, y - 6, 43.7, 10, 10, 1.4, rubber, 0.15)
            label(x, y - 6, 44.42, "H750", 1.98, metal)
            box(x, y + 7, 43.72, 9.7, 12, 1.43, black, 0.1)
            for i in range(13):
                for dx in (-5.39, 5.39):
                    box(x + dx, y + 2 + 0.82 * i, 43.36, 1.25, 0.44, 0.47, metal, 0.08)
            for i in range(7):
                box(x - 4.9 + i * 1.65, y - 15, 43.48, 0.86, 1.6, 0.95, tan, 0.08)
            label(x, y + 20, 43.03, "SEED 3", 2.3, white)
        elif ref.startswith(("P", "DS")) or fp.startswith(("SS", "MSS")):
            for u, v in pts:
                cyl(u, v, 31.3, 1.52, 0.64, metal, 0.21)
                cyl(u, v, 31.83, 0.61, 0.72, metal, 0.07)
    group = "mounting"
    for u, v in pos["mounts"]:
        cyl(334 - u, v, 31.78, 5.4, 1.56, metal, 0.27)
        cyl(334 - u, v, 32.56, 2.5, 0.07, dark, n=6)


def flip(sources, target):
    # Turn an assembly over about the longitudinal centreline.
    from mathutils import Matrix

    transform = Matrix.Translation((334, 0, 60.4)) @ Matrix.Rotation(pi, 4, "Y")
    bpy.context.view_layer.update()
    for src in sources:
        for orig in groups[src]:
            obj = orig.copy()
            scene.collection.objects.link(obj)
            if "z0" in obj:
                del obj["z0"]
            obj.matrix_world = transform @ orig.matrix_world
            groups.setdefault(target, []).append(obj)


def internals():
    global group
    board("deck", 0, 0, 31)
    board("insert", *pos["boards"][0], 8)
    underside()
    group = "keeper"
    solid("keeper", 292, 78, 34.3, black)
    cyl(292, 78, 35.3, 6, 2, metal)
    flip(["headers"], "under")
    flip(["lid", "caps", "keeper", "deckParts", "panel", "strip"], "flipped")
    group = "modules"
    for x, y, w, h, name, color in [(138, 106, 33, 38, "5 V", green), (202, 109, 24, 27, "24 V", blue)]:
        box(x, y, 9, w, h, 1.6, color, 0.8)
        for dy in [-1, 1]:
            for n in range(8):
                cyl(x - 8.89 + 2.54 * n, y + dy * (h / 2 - 2.5), 9.85, 1.55, 0.14, gold)
        box(x, y, 10.5, 6, 6, 1.4, black, 0.2, 45)
        label(x, y + 7.5, 9.87, name, 2.45, white)
    cyl(128, 101, 16, 7, 12, black, 0.25)
    cyl(128, 101, 22, 6, 0.18, metal)
    box(149, 106, 12, 7, 9, 4, key, 0.35)
    for x, y in [(149, 106), (202, 109)]:
        box(x, y, 12.5, 7.9, 8.1, 5.3, key, 0.46)
        label(x, y, 15.2, "4R7", 1.96, metal)
    for x, y in [(194, 107), (210, 107)]:
        cyl(x, y, 14.9, 6.5, 10.2, black, 0.35)
        cyl(x, y, 20, 5.8, 0.13, metal)
    mounted = dict(floor=0, base=0, ports=0, modules=0, insert=0, insertParts=0)
    if "installed" in args:
        render("installed", mounted, (167, 78, 10), (-19, -194, 782), 382, 1.79)
    if "exploded" in args:
        lift = {k: 48 for k in ("modules", "insert", "insertParts")}
        panel_lift = {k: 117 for k in ("deck", "deckParts", "panel", "strip", "under")}
        render(
            "exploded",
            {**mounted, **lift, **panel_lift, "lid": 201, "keeper": 201, "caps": 269, "band": 269},
            (167, 78, 161),
            (-197, -604, 260),
            466,
            1.01,
        )
    if "front" in args:
        render(
            "front",
            dict(floor=0, deck=-26, deckParts=-26, panel=-26, strip=-26),
            (167, 78, 12),
            (-31, -200, 670),
            378,
            1.83,
        )
    back = dict(reverse=0, headers=0, flipped=0, mounting=0, floor=0)
    if "back" in args:
        render("back", back, (167, 78, 26), (15, -210, 730), 378, 1.84)
    if "sockets" in args:
        render("sockets", back, (147, 59, 35), (-121, -226, 436), 106, 1.28)
    if "copper" in args:
        render("copper", dict(deck=-30, floor=0), (167, 78.5, 1), (0, 0, 620), 350, 2.03)
    if "audio" in args:
        render("audio", dict(insert=0, insertParts=0), (275, 74, 10), (135, -172, 419), 86, 1.48)


if any(n in args for n in ("exploded", "installed", "sockets", "copper", "audio", "front", "back")):
    internals()
