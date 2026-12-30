# SPDX-License-Identifier: GPL-3.0-or-later
"""Assemble read-only F, J and annexes. All scene changes are transient."""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ground"))
import bpy
from mathutils import Vector
from rjsm_inputs import WORK, terminal

here = Path(__file__).resolve().parent
root = Path(sys.argv[-1]).resolve()
ground = WORK / "ground/f"
spec = json.loads((here / "dimensions.json").read_text())
heights = json.loads((here / "elevations.json").read_text())
bpy.ops.wm.open_mainfile(filepath=str(ground / "projection.blend"))
scene = bpy.context.scene


def terrain(x, y):
    if y < -21:
        return -0.03
    if x < -96:
        return min(0.91, (-x - 96) * 0.0095) * max(0, min(1, (45 - y) / 14))
    if x > 96:
        return -0.1 * min(1, (x - 96) / 9)
    return 0


for ob in list(bpy.data.collections["Ground"].all_objects):
    if ob["layer"] == "Kerb":
        ob.hide_render = True
    for vert in ob.data.vertices:
        x, y, _ = vert.co
        z = terrain(x, y) + ob["priority"] * 0.002
        if ob["layer"] in ("Walk", "Verge"):
            z += 0.13
        if ob["layer"].startswith("Cross") and y > -20.83:
            z = 0.117
        vert.co.z = z


def link(path, x, y, z):
    with bpy.data.libraries.load(str(path), link=True) as (_, loaded):
        loaded.collections = ["10_LOD0"]
    obj = bpy.data.objects.new(path.stem, None)
    obj.instance_type = "COLLECTION"
    obj.instance_collection = loaded.collections[0]
    obj.location = (x, y, z)
    scene.collection.objects.link(obj)


link(terminal("j"), 0, 0, 0)
for name, (x, y, _w, _d, _h) in spec.items():
    link(root / name / f"RJSM_{name}.blend", x, y, heights[name][0] - 28.5)

for panel in json.loads((ground / "furniture.json").read_text()):
    name = panel["asset"]
    original = bpy.data.objects.get(name + "_LOD0") or bpy.data.objects[name]
    inst = original.copy()
    scene.collection.objects.link(inst)
    inst.hide_render = False
    inst.hide_set(False)
    inst.location = (panel["x"], panel["y"], terrain(panel["x"], panel["y"]))
    inst.rotation_euler.z = math.radians(5 - panel["local_y_true_deg"])


def surface(label, mat, xs, ys, bias):
    verts = [(x, y, terrain(x, y) + bias) for y in ys for x in xs]
    faces = []
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a = j * len(xs) + i
            faces.append((a, a + 1, a + 1 + len(xs), a + len(xs)))
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(verts, [], faces)
    uv = mesh.uv_layers.new()
    for loop in mesh.loops:
        x, y, _z = verts[loop.vertex_index]
        uv.data[loop.index].uv = (x / 8, y / 8)
    mesh.materials.append(bpy.data.materials["RJSM_" + mat])
    scene.collection.objects.link(bpy.data.objects.new(label, mesh))


surface(
    "QA_Terrain",
    "grass",
    [-550, -202, -192, -167, -127, -96, 0, 96, 105, 141, 550],
    [-500, -25, -21, -19, 0, 20, 31, 45, 500],
    -0.021,
)
surface(
    "QA_WestCourt", "asphalt", [-202, -192, -167, -127, -96, -38], [-19, 0, 31], -0.015
)
surface("QA_EastCourt", "asphalt", [71, 96, 105, 141], [-20, 0, 20], -0.018)
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.render.resolution_percentage = 100
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.world = bpy.data.worlds.new("Overcast")
scene.world.use_nodes = True
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.angle = 0.13
sun.rotation_euler = Vector((0.5, -0.77, -1)).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
shots = [
    ("parking", (-127, -36, 1.86), (-127, 14.4, 4.35), 44),
    ("cargo", (75, 49, 4.65), (107, 4, 3), 32),
    ("office", (-145, -42, 2.0), (-127, 14, 4.3), 42),
    ("cockpit", (6, 131, 4.65), (2, 9, 2.7), 16),
    ("west", (-59, 85, 4.65), (-134, 13, 3.5), 30),
    ("oblique", (84, 244, 162), (-25, 2, 0), 25),
    ("east-road", (143, -39, 5.4), (108, 0, 3.2), 28),
    ("west-roofs", (-92, -78, 57), (-136, 10, 0), 24),
    ("cargo-night", (75, 49, 4.65), (107, 4, 3), 32),
    ("office-night", (-145, -42, 2.0), (-127, 14, 4.3), 42),
    ("west-night", (-59, 85, 4.65), (-134, 13, 3.5), 30),
    ("cockpit-night", (6, 131, 4.65), (2, 9, 2.7), 16),
    ("oblique-night", (84, 244, 162), (-25, 2, 0), 25),
]
fixtures = []
for x in (82, 92, 102, 113, 122, 132):
    for side in (-1, 1):
        bpy.ops.object.light_add(type="AREA", location=(x, 0.8 + side * 7.2, 4.52))
        lamp = bpy.context.object
        lamp.data.size = 1.25
        lamp.data.color = (1, 0.83, 0.61)
        fixtures.append(lamp)
for panel in json.loads((ground / "furniture.json").read_text()):
    if panel["asset"] == "Lamp":
        bpy.ops.object.light_add(
            type="AREA", location=(panel["x"], panel["y"] + 1.18, 7.3)
        )
        lamp = bpy.context.object
        lamp.data.size = 1.1
        lamp.data.color = (1, 0.81, 0.6)
        fixtures.append(lamp)
for name, eye, aim, lens in shots:
    night = name.endswith("night")
    for lamp in fixtures:
        lamp.data.energy = (950 if lamp.location.z > 7 else 55) if night else 0
    cam.location = eye
    cam.data.lens = lens
    cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
        (0.04, 0.06, 0.12, 1) if night else (0.77, 0.85, 1, 1)
    )
    sun.data.energy = 0.05 if night else 2
    scene.render.filepath = str(root / (name + ".png"))
    bpy.ops.render.render(write_still=True)
