"""Bare-board close-ups. The camera points at the axis of the added drill."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pcb_review_06.render import aim, back, board, folder, light, material, res, scene

role = "power" if back else "signal"
x, y = json.loads((folder / f"{role}.json").read_text())["center"]
target = Vector(((x - 168) * (-0.1 if back else 0.1), (91.95 - y) * 0.1, 0))
board(role)
bpy.ops.mesh.primitive_plane_add(size=32, location=target + Vector((0, 0, -0.21)))
bpy.context.object.data.materials.append(material("Studio slate", (0.012, 0.018, 0.027), 0.93))
for offset, power, size, color in [
    ((-9, -7, 21), 3700, 17, (1, 0.935, 0.83)),
    ((12, 5, 13), 1450, 11, (0.80, 0.89, 1)),
    ((-4, 18, 9), 2300, 13, (0.92, 0.97, 1)),
]:
    light(target + Vector(offset), power, size, color)
    aim(bpy.context.object, target)
bpy.ops.object.camera_add(location=target + Vector((0.68, -1.6, 3.05)))
camera = scene.camera = bpy.context.object
camera.data.lens = 72
camera.data.clip_start = 0.01
aim(camera, target)
scene.render.resolution_y = round(res * 0.7)
bpy.ops.render.render(write_still=True)
