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
    ("angled", (38, -53, 24), (0, 0, 3), 38, 0),
    ("front", (-13, -47, 3.3), (0, -14, 3.7), 40, 0),
    ("rear", (-37, 52, 14), (0, 0, 3), 36, 0),
    ("dusk", (28, -52, 6), (0, 0, 3), 38, 0),
] + [(f"lod{i}", (51, -90, 22), (0, 0, 3), 57, i) for i in range(4)]:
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
