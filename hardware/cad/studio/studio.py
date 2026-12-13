"""Render installed and separated CAD parts in the PCB review lighting rig."""

import json
import sys
from collections import defaultdict
from math import cos, pi, radians, sin
from pathlib import Path

import bpy
import numpy as np
from lighting import example
from revisions import T4, board_hashes, cooling_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pcb_review_06.render import aim, board, folder, light, material, res, scene, view

parts = folder / "mesh"
trials = "--trials" in sys.argv
kit = folder / "kit"
if trials:
    for name, digest in board_hashes(True).items():
        if json.loads((folder / f"{name}.json").read_text())["sha256"] != digest:
            raise ValueError(f"Expected trial data for {name}")
    for name in ("layout.json", "shell.stl"):
        if (kit / name).read_bytes() != (T4 / name).read_bytes():
            raise ValueError(f"Check T4 CAD export for {name}")
    scene.render.stamp_note_text = f"cooling={cooling_hash()} "

data = {}
for row in (parts / "captured.scad").read_text().splitlines():
    if " = [" in row:
        key, value = row.split(" = ", 1)
        data[key] = json.loads(value.strip(";"))
exploded = view == "exploded"
night = view == "lights"
state = example(parts / "channel-map.csv")
if view == "panel":
    state = dict.fromkeys(state, 0)

layers = [0, 164, 306, 452, 588] if exploded else [0] * 5


def pos(x, y, z, level=0):
    return (x - 169) * 0.1, (96.2 - y) * 0.1, (z + layers[level]) * 0.1


def finish(n, c, r=0.4, m=0.0, glow=0):
    mat = material(n, c, r, m)
    if glow:
        p = mat.node_tree.nodes["Principled BSDF"]
        p.inputs["Emission Color"].default_value = (*c, 1)
        p.inputs["Emission Strength"].default_value = glow
    return mat


panel = finish("Satin graphite", (0.048, 0.064, 0.082), 0.39, 0.52)
shell = finish("Carbon", (0.034, 0.043, 0.055), 0.48, 0.22)
keys = finish("Key graphite", (0.062, 0.079, 0.097), 0.42, 0.19)
grip = finish("Rotary grip", (0.017, 0.022, 0.027), 0.48, 0.12)
lens = finish("Smoked glass", (0.009, 0.015, 0.020), 0.2, 0.32)
steel = finish("Nickel", (0.52, 0.56, 0.63), 0.29, 0.90)
gun = finish("Gunmetal", (0.12, 0.15, 0.18), 0.32, 0.80)
gold = finish("Brass", (0.82, 0.47, 0.16), 0.29, 0.85)
ink = finish("Porcelain", (0.77, 0.84, 0.87), 0.49)
muted = finish("Silver ink", (0.49, 0.58, 0.62), 0.37, 0.36)
amber = finish("Amber", (0.98, 0.32, 0.041), 0.34, 0.18)
mint = finish("Sea glass", (0.034, 0.50, 0.43), 0.31, 0.21)
jade = finish("Panel PCB", (0.015, 0.124, 0.087), 0.43, 0.22)
off = finish("Unlit lens", (0.038, 0.063, 0.068), 0.23, 0.28)
black = finish("Matte black", (0.005, 0.006, 0.009), 0.64)
lime = finish("Green indicator", (0.077, 0.95, 0.195), 0.3, 0, 3.9)
aqua = finish("RGB ring", tuple(state["ring_" + c] for c in "rgb"), 0.3, 0, 3.6)
diffuser = finish("Tinted diffuser", (0.009, 0.37, 0.051), 0.32, 0, 1.8)
ring = finish("Ring diffuser", (0.005, 0.32, 0.61), 0.32, 0, 1.55)
mark = finish("Index paint", (0.87, 0.91, 0.94), 0.45, 0, 0.44)
fire = finish("Yellow indicator", (1, 0.56, 0.012), 0.27, 0, 4.2)


def bevel(o, w):
    if w:
        mod = o.modifiers.new("Edge highlights", "BEVEL")
        mod.width = w * 0.1
        mod.segments = 3
        mod.limit_method = "ANGLE"
        mod.angle_limit = 0.55
        mod.use_clamp_overlap = o.name.startswith(("controls_lid", "r6_"))
        mod.harden_normals = True
        o.modifiers.new("Flat faces", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def piece(name, mat, level=0, edge=0, root=parts):
    bpy.ops.wm.stl_import(filepath=str(root / (name + ".stl")), use_facet_normal=False)
    o = bpy.context.object
    g = o.data
    xyz = np.empty(len(g.vertices) * 3, dtype=np.float32)
    g.vertices.foreach_get("co", xyz)
    xyz = xyz.reshape(-1, 3)
    if name == "r6_lid":
        xyz[:, 1] = 192.4 - xyz[:, 1]
        xyz[:, 2] = 45.6 - xyz[:, 2]
    if name == "r6_rear_plate":
        xyz[:] = np.column_stack((xyz[:, 0] + 12, xyz[:, 2] - 1.6, 43.6 - xyz[:, 1]))
    g.materials.append(mat)
    if name in ("controls_keycaps", "controls_knobs"):
        g.materials.append(mark)
        faces = np.empty(len(g.polygons) * 3, dtype=np.int32)
        g.polygons.foreach_get("vertices", faces)
        z = xyz[faces.reshape(-1, 3), 2]
        bottom = [48.9] if name == "controls_keycaps" else [63.4, 65.9]
        inset = np.logical_or.reduce([np.all(abs(z - h) < 0.005, axis=1) for h in bottom])
        ids = inset.astype(np.int32)
        if name == "controls_keycaps":
            g.materials.append(diffuser)
            g.materials.append(black)
            cen = xyz[faces.reshape(-1, 3)].mean(1)
            nearest = np.full(len(cen), 1e6)
            selected = np.zeros(len(cen), dtype=bool)
            for key, _, _, _, _, x, y, *rest in data["buttons"]:
                dist = (cen[:, 0] - x) ** 2 + (cen[:, 1] - y) ** 2
                selected[dist < nearest] = bool(state.get(key))
                nearest = np.minimum(dist, nearest)
            ids[selected] = 2
            ids[selected & inset] = 3
        g.polygons.foreach_set("material_index", ids)
    elif name == "controls_ring_lens":
        g.materials.append(gun)
        faces = np.empty(len(g.polygons) * 3, dtype=np.int32)
        g.polygons.foreach_get("vertices", faces)
        xy = xyz[faces.reshape(-1, 3), :2].mean(1)
        g.polygons.foreach_set(
            "material_index", (np.linalg.norm(xy - [244, 78], axis=1) > 26.02).astype(np.int32)
        )
    elif name in ["controls_meters", "controls_ring", "controls_banks", "controls_button_indicators"]:
        g.materials.append(gun)
        faces = np.empty(len(g.polygons) * 3, dtype=np.int32)
        g.polygons.foreach_get("vertices", faces)
        g.polygons.foreach_set(
            "material_index", (xyz[faces.reshape(-1, 3), 2].mean(1) > 43.55).astype(np.int32)
        )
    xyz[:] = (xyz - [169, 96.2, 0]) * [0.1, -0.1, 0.1]
    g.vertices.foreach_set("co", xyz.ravel())
    g.flip_normals()
    g.update()
    o.location.z = layers[level] * 0.1
    return bevel(o, edge)


def photo():
    floor = -0.012 if view != "lever" else 1.45
    if trials:
        floor = -19.36 if exploded else -2.96
    bpy.ops.mesh.primitive_plane_add(size=900 if trials and exploded else 400, location=(0, 0, floor))
    bpy.context.object.data.materials.append(material("Studio slate", (0.022, 0.030, 0.043), 0.93))
    light((-16, -6, 29), 7200, 23, (1, 0.935, 0.83))
    light((18, 4, 21), 3150, 16, (0.80, 0.89, 1))
    light((-7, 30, 12), 3700, 21, (0.92, 0.97, 1))
    light((4, -28, 11), 3600, 24, (0.78, 0.89, 1))
    light((2, 29, 9), 3200, 17, (1, 0.92, 0.82))
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4 if trials else 2
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.lens = 74
    cam.data.clip_end = 500 if trials and exploded else 300
    loc, target, ratio = {
        "lights": ((7, -35, 88), (-0.4, -0.4, 2.6), 0.632),
        "panel": ((0, 0, 86), (0, 0, 0), 192.4 / 370),
        "complete": ((-23, -66, 64), (-0.45, -0.6, 2.75), 0.645),
        "front": ((-27, -67, 52), (0, -0.5, 2), 0.602),
        "rear": ((26, 79, 37), (0, 0.45, 2.0), 0.48),
        "open": ((25, -56, 68), (0, -0.45, 1.7), 0.65),
        "lever": ((23.1, -10.3, 9.2), (14.65, 1.15, 3.22), 0.875),
        "installed": ((-15, -45, 84), (-0.4, 0.0, 1.65), 0.705),
        "ports": ((14, 83, 28), (-0.6, 0.35, 2.9), 0.46),
        "exploded": ((-23, -85, 75), (0, 0, 32), 1.39),
    }[view]
    if trials:
        if exploded:
            loc, target, ratio = (-24, -92, 62), (0, 0, 23), 1.72
            light((-21, -26, -16.8), 2400, 16, (0.90, 0.94, 1))
            light((3, -20, -5), 4600, 18, (0.87, 0.94, 1))
        elif view == "ports":
            loc, target, ratio = (26, 82, 24), (-0.6, 0.35, 1.1), 0.49
        elif view == "complete":
            loc, target, ratio = (-24, -71, 51), (-0.45, -0.55, 1.0), 0.656
        if view in ("complete", "ports", "installed"):
            light((-8, 24 if view == "ports" else -24, 0.6), 1150, 15, (0.8, 0.9, 1))
    if view == "panel":
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 37
    if night:
        scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12
        for o in scene.objects:
            if o.type == "LIGHT":
                o.data.energy *= 0.115
                o.data.color = (0.55, 0.72, 1)
        light((-20, 10, 8), 850, 13, (0.24, 0.55, 1))
        light((22, -5, 9), 540, 12, (1, 0.42, 0.12))
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        glare = tree.nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        glare.quality = "HIGH"
        glare.threshold = 0.65
        glare.size = 7
        tree.links.new(tree.nodes.new("CompositorNodeRLayers").outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], tree.nodes.new("CompositorNodeComposite").inputs["Image"])
    if exploded:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = 94 if trials else 77
        light((0, -23, 78), 16500, 28, (0.85, 0.90, 1))
        panel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.18
        light((-21, -22, 56), 11200, 25, (1, 0.95, 0.88))
        light((24, -8, 57), 9300, 22, (0.73, 0.86, 1))
        light((-10, 24, 52), 2300, 18, (0.85, 0.95, 1))
    cam.location = loc
    aim(cam, target)
    scene.render.resolution_y = round(res * ratio)
    bpy.ops.render.render(write_still=True)


def render():
    if view in ("front", "rear", "open"):
        piece("r6_shell", shell, edge=0.14)
        piece("r6_rear_plate", panel, edge=0.13)
        if view != "open":
            piece("r6_lid", panel, edge=0.09)
    elif view == "lever":
        for part, mat in [
            ("arm", panel),
            ("guard", gun),
            ("bracket", keys),
            ("shims", gold),
            ("heads", steel),
            ("shaft", steel),
        ]:
            piece("r5_" + part, mat, edge=0.1)
    else:
        assembly()
    photo()


# Small, illustrative details are batched by finish to avoid thousands of objects.
batches = defaultdict(lambda: ([], []))


def solid(x, y, z, d, h, mat, level=3, depth=None, angle=0, n=40, rear=False):
    vs, fs = batches[mat]
    base = len(vs)
    if depth is not None:
        points = [(-d / 2, -depth / 2), (d / 2, -depth / 2), (d / 2, depth / 2), (-d / 2, depth / 2)]
    else:
        points = [(d / 2 * cos(2 * pi * i / n), d / 2 * sin(2 * pi * i / n)) for i in range(n)]
    a = radians(angle)
    for height in (0, h):
        for u, v in points:
            dx = u * cos(a) - v * sin(a)
            dy = v * cos(a) + u * sin(a)
            if rear:
                vs.append(pos(x - dx, y - height, z + dy, level))
            else:
                vs.append(pos(x + dx, y - dy, z + height, level))
    n = len(points)
    fs.extend([list(range(base + n - 1, base - 1, -1)), list(range(base + n, base + 2 * n))])
    for i in range(n):
        j = (i + 1) % n
        fs.append((base + i, base + j, base + j + n, base + i + n))


def line(x, y, w, h, mat=muted, z=45.63, a=0, level=3):
    solid(x, y, z, w, 0.024, mat, level, depth=h, angle=a)


def flush():
    for mat, (verts, faces) in batches.items():
        mesh = bpy.data.meshes.new(mat.name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        mesh.materials.append(mat)
        scene.collection.objects.link(bpy.data.objects.new(mat.name, mesh))


font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def label(x, y, text, size, mat=ink, z=45.65, align="CENTER", rear=False):
    c = bpy.data.curves.new(text, "FONT")
    c.font = font
    c.body = text
    c.align_x = align
    c.align_y = "CENTER"
    c.space_character = 1.07
    c.size = size * 0.1
    c.resolution_u = 5
    c.materials.append(mat)
    o = bpy.data.objects.new(text, c)
    scene.collection.objects.link(o)
    o.location = pos(x, y, z, 0 if rear else 3)
    if rear:
        o.rotation_euler = (pi / 2, 0, pi)


def screw(x, y, z=45.6, level=3, diam=4.1):
    solid(x, y, z - 0.07, diam, 0.21, gun, level)
    solid(x, y, z + 0.14, diam * 0.85, 0.065, keys, level)
    solid(x, y, z + 0.206, diam * 0.46, 0.008, black, level, n=6)


def indicators():
    # Face legends and an example powered display, separate from the physical meshes.
    for x, y in data["lid_fasteners"]:
        screw(x, y)
    for _, kind, _, _, _, x, y, ang, holes, _ in data["buttons"]:
        a = radians(ang)
        for dx, dy in holes:
            screw(x + dx * cos(a) - dy * sin(a), y + dx * sin(a) + dy * cos(a))
    for x in (73, 143):
        for y in (123, 145):
            screw(x, y)
    screw(316, 82, 58.49, 4, 3.8)
    for a in (22.5, 157.5, 286):
        screw(244 + 28.5 * cos(radians(a)), 78 + 28.5 * sin(radians(a)), 49.8, 3)
    for x, y in (
        [(160, 19), (160, 43)]
        + [(x, y) for x in [43.9, 100.9] for y in [14.75, 41.75]]
        + [(x, y) for x in [76, 95, 114, 133] for y in (97, 102)]
        + [(x, y + d) for x, y in [(307, 27), (316, 54)] for d in (-9.5, 9.5)]
    ):
        screw(x, y, 47.8)
    for key, x, y, d, _, text in data["knobs"]:
        # Scale and direction match the engraved index.
        r = d / 2 + 1.75
        for i in range(-15, 16):
            a = radians(i * 9)
            length = 1.67 if i % 5 == 0 else 1.0
            line(
                x + r * sin(a),
                y - r * cos(a),
                0.48 if i % 5 == 0 else 0.29,
                length,
                ink if i % 5 == 0 else muted,
                a=-i * 9,
            )
        if key != "scene_depth":
            label(x, y + r + 1.3, text, 2.95 if d > 20 else 2.35)
    for i in range(8):
        a = radians(i * 45)
        solid(244 + 24 * cos(a), 78 + 24 * sin(a), 46.405, 2.5, 0.05, aqua if view != "panel" else off)
    for i in range(4):
        solid(82 + 19 * i, 103, 45.61, 1.85, 0.07, lime if state[f"bank_{i}"] else off)
    for j, y in enumerate([21.25, 35.25]):
        for i in range(20):
            col = lime if state["meter_" + ("input" if j == 0 else "output") + "_" + str(i)] else off
            line(43.9 + 3 * i, y, 1.48, 2.18, col)
    for i, v in enumerate(["−24", "−12", "−6", "−3", "0", "+3"]):
        label(44.3 + i * 11.15, 28.25, v, 2.18, muted)
    label(37.8, 21.25, "IN", 2.35)
    label(37.8, 35.25, "OUT", 2.35)
    solid(160, 31, 42.8, 24.5, 2.64, lens, 3, depth=15.5)
    for digit, x in enumerate([152, 160, 168]):
        solid(x + 3.48, 36, 45.46, 0.62, 0.012, off)
        for seg, dx, dy in [
            ("a", 0, -5),
            ("b", 2.7, -2.5),
            ("c", 2.7, 2.5),
            ("d", 0, 5),
            ("e", -2.7, 2.5),
            ("f", -2.7, -2.5),
            ("g", 0, 0),
        ]:
            line(
                x + dx,
                31 + dy,
                4.5 if not dx else 0.93,
                0.93 if not dx else 4,
                fire if state[f"digit_{digit}_{seg}"] else off,
                z=45.46,
            )
    label(160, 12.3, "B P M", 2.35, muted)
    for i in range(33):
        h = 10 if i % 8 == 0 else 6.4 if i % 4 == 0 else 3.4
        line(108 + 1.87 * (i - 16), 134, 0.46, h, ink if i % 8 == 0 else muted, z=45.67)
    label(108, 147.7, "X - P A D", 2.6)
    label(55, 49.7, "ISOLATE FX", 3, amber)
    line(20, 49.7, 42, 0.28, gun)
    line(123, 49.7, 108, 0.28, gun)
    label(244, 14, "SCENE FX", 3, amber)
    for x in (214, 274):
        line(x, 14, 35, 0.28, gun)
    label(316, 111, "RELEASE", 2.85, amber)
    label(316, 115, "F X", 2.25, muted)
    label(316, 39.2, "TYPE", 2.25)
    label(307, 12, "SETTINGS", 2.25)
    for x, y in [(307, 27), (316, 54)]:
        solid(x, y, 43.2, 13.6, 1.8, black, 3, depth=5.6)
        solid(x, y, 44, 4.5, 4, keys, 4, depth=4.6)
        line(x, y, 0.67, 3.8, amber, z=48.02, level=4)
    # Palm rest print stays on the lid when the assembly separates.
    line(169, 159, 309, 0.32, gun)
    for i, h in enumerate([2.8, 5.8, 9.4, 6.2, 3.5]):
        line(15 + 1.65 * i, 174, 1.09, h, amber)
    label(26, 174, "AFX–1000", 12.1, ink, align="LEFT")
    label(323, 172, "STEREO  EFFECTS  PROCESSOR", 3.45, ink, align="RIGHT")
    label(323, 177, "S I G N A L    /    S 0 6        P O W E R    /    P 0 6", 2.43, muted, align="RIGHT")


def sockets():
    # Illustrative panel hardware, using the centers from the CAD cutout table.
    def plug(x, z, d, y, length, mat, depth=None, n=48):
        solid(x, -y, z, d, length, mat, 0, depth=depth, n=n, rear=True)

    for key, kind, x, z, w, h, _ in data["rear_ports"]:
        if kind == "round":
            rca = "rca" in key
            plug(x, z, w + 3, 1.57, 1.15, gun if rca else steel, n=6)
            plug(x, z, w, 2.72, 3.3 if rca else 1.1, gold if rca else steel)
            if rca:
                plug(x, z, 6.7, 6.02, 0.18, ink if key.endswith("l") else amber)
                plug(x, z, 3.4, 6.2, 0.1, gun)
                plug(x, z, 2.6, 6.3, 0.05, black)
            else:
                plug(x, z, 7, 3.82, 0.04, black)
            label(x, -1.65, key[-1].upper(), 2.6, muted, z=23, rear=True)
        else:
            plug(x, z, w + 1.7, 1.5, 1, gun if key == "service_usb" else keys, h + 1.6)
            plug(x, z, w - 0.4, 2.5, 0.3, black, h - 0.4)
            if key == "dc_input":
                plug(x, z, 8.2, 2.81, 0.42, gun)
                plug(x, z, 6.4, 3.23, 0.04, black)
                plug(x, z, 2.1, 3.27, 0.15, steel)
            if key == "service_usb":
                plug(x, z, 8.7, 2.8, 0.3, steel, 1.45)
            if key in ("line_mode", "power_switch", "hardware_bypass"):
                plug(x, z, 4, 2.8, 3.4, grip, 4.2)
                plug(x, z, 1, 6.2, 0.1, ink, 3)
    for x, name in [
        (65, "AUDIO IN"),
        (167, "AUDIO OUT"),
        (118, "SD"),
        (223, "BYPASS"),
        (241, "MODE"),
        (263, "USB"),
        (288, "12 V"),
        (302, "POWER"),
    ]:
        label(x, -1.68, name, 2.75, ink, z=31, rear=True)
    for x in [20, 318]:
        for z in (8, 28):
            plug(x, z, 5.5, 1.6, 0.7, gun)
            plug(x, z, 2.35, 2.3, 0.1, black, n=6)


def assembly():
    if trials:
        piece("shell", shell, edge=0.12, root=kit)
        piece("fasteners", steel, root=kit)
        for name, mat, edge in [
            ("sink", gun, 0.06),
            ("feet", grip, 0.12),
            ("foot_screws", steel, 0),
            ("aln", ink, 0.025),
            ("interface", mint, 0.01),
            ("bond", keys, 0),
        ]:
            obj = piece(name, mat, edge=edge, root=kit)
            if exploded:
                obj.location.z -= 16.4
    else:
        piece("cooling_shell", shell, edge=0.12)
    piece("base_rear_panel", panel, edge=0.09)
    sockets()
    for name in ("signal", "power"):
        board(name)
        for key in [name, name + " laminate"]:
            bpy.data.objects[key].location = (
                -0.1,
                0.425,
                0.835 + layers[1] * 0.1 if name == "signal" else 0.95 + layers[1] * 0.1,
            )
    piece("base_board_heads", steel, 1)
    if view in ("exploded", "installed"):
        from population import populated

        ceramic = finish("Ceramic", (0.47, 0.26, 0.117), 0.51)
        populated(solid, (steel, grip, keys, ceramic, gold, jade, ink), folder, trials)
    if view != "installed":
        for name, mat, level, width in [
            ("controls_lid", panel, 3, 0.025),
            ("controls_knobs", grip, 4, 0.06),
            ("controls_keycaps", keys, 4, 0),
            ("controls_guide", keys, 2, 0),
            ("controls_pot_hardware", steel, 3, 0),
            ("controls_touch_lens", lens, 3, 0),
            ("controls_touch_backer", grip, 2, 0),
            ("controls_ring_lens", ring if view != "panel" else off, 3, 0.05),
            ("controls_meters_lenses", lens, 3, 0),
            ("controls_banks_lenses", lens, 3, 0),
            ("controls_ring", jade, 2, 0),
            ("controls_meters", jade, 2, 0),
            ("controls_banks", jade, 2, 0),
            ("controls_display", keys, 2, 0),
            ("controls_button_indicators", jade, 2, 0),
            ("panel_mechanisms_r37", keys, 2, 0),
            ("panel_ground_r16_support", keys, 2, 0),
            ("panel_ground_r17_selectors", gun, 2, 0),
            ("panel_ground_r18_guide", gun, 2, 0),
            ("cap_handle_r2", amber, 4, 0.25),
        ]:
            if level == 2 and not exploded:
                continue
            piece(name, mat, level, width)
        indicators()
    for name, mat in [
        ("lever_nominal", gun),
        ("fixture", grip),
        ("substrate", jade),
        ("lever_bracket", keys),
        ("lever_guard", gun),
        ("pivot_shims", gold),
        ("pivot_shaft", steel),
        ("spring_pins_nominal", steel),
        ("right_screw_heads", steel),
    ]:
        piece("sensor_" + name, mat, 0, 0.04)
    piece("frame", gun)
    if view not in ("exploded", "installed"):
        # Model the visible area of the 2.54 mm pitch intake screens only.
        for center in (45, 145):
            for i in range(-7, 8):
                offset = i * 2.54
                span = 2 * (18**2 - offset**2) ** 0.5
                solid(-14.85, center + offset, 22.8 - span / 2, 0.254, span, steel, 0, depth=0.254)
                solid(-14.596, center, 22.8 + offset, 0.254, 0.254, steel, 0, depth=span)
                solid(338.15, center + offset, 8, 0.254, 30, steel, 0, depth=0.254)
                if abs(offset) < 15:
                    solid(338.404, center, 23 + offset, 0.254, 0.254, steel, 0, depth=36)
    # Fan receiving envelopes also contain the unseen volume of blades.
    piece("cooling_fans", grip)
    for y in (45, 145):
        for diameter, dx, fan_finish in [(34, -14.1, black), (14, -14.25, keys), (9, -14.32, gun)]:
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=64,
                radius=0.05 * diameter,
                depth=0.01,
                location=pos(dx, y, 22.8),
                rotation=(0, pi / 2, 0),
            )
            bpy.context.object.data.materials.append(fan_finish)
    flush()


render()
