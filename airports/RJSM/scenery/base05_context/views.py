# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(sys.argv[-1]).resolve()
root.mkdir()
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("Sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"].inputs[0]
scene.render.engine = "CYCLES"
scene.cycles.samples = 5
scene.cycles.use_denoising = True
scene.render.resolution_x = 1000
scene.render.resolution_y = 470
scene.render.resolution_percentage = 100
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.rotation_euler = Vector((-0.4, 0.8, -1)).to_track_quat("-Z", "Y").to_euler()
sun.data.angle = 0.07
bpy.ops.mesh.primitive_plane_add(size=3200)
mat = bpy.data.materials.new("PreviewOnly")
mat.diffuse_color = (0.17, 0.19, 0.16, 1)
bpy.context.object.data.materials.append(mat)
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.clip_end = 3000
for name, pos, target, lens, lod in [
    ("angled", (-82, 118, 51), (0, 0, 6), 38, 0),
    ("near", (-48, 41, 6), (-28, 10, 5), 42, 0),
    ("top", (0, -0.001, 150), (0, 0, 0), 42, 0),
    ("end", (105, -70, 15), (0, 0, 5), 31, 0),
    ("dusk", (-82, 118, 51), (0, 0, 6), 38, 0),
    ("sw", (-175, 963, 200), (0, 0, 6), 28, 3),
] + [(f"lod{i}", (45, 195, 36), (0, 0, 5), 49, i) for i in range(4)]:
    if "ContextCourt" in bpy.data.filepath:
        pos, target, lens = {
            "angled": ((71, -115, 92), (0, 0, 5), 28),
            "near": ((-32, -72, 6), (-10, -35, 3), 41),
            "top": ((0, -0.001, 190), (0, 0, 0), 38),
            "sw": ((62, -828, 100), (0, 0, 4), 28),
        }.get(name, (pos, target, lens))
    for j in range(4):
        bpy.data.collections[f"{j + 1}0_LOD{j}"].hide_render = j != lod
    sky.default_value = (
        (0.05, 0.076, 0.13, 1) if name == "dusk" else (0.54, 0.69, 0.89, 1)
    )
    sun.data.energy = 0.09 if name == "dusk" else 3.7
    cam.data.lens = lens
    cam.location = pos
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    scene.render.filepath = str(root / (name + ".png"))
    bpy.ops.render.render(write_still=True)
