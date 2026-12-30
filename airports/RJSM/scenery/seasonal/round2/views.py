# SPDX-License-Identifier: GPL-3.0-or-later
"""Non-saving side-by-side study. No simulator package is produced."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

out = Path(bpy.data.filepath).parent / "views"
out.mkdir()
scene = bpy.context.scene
levels = [bpy.data.collections[f"{i + 1}0_LOD{i}"] for i in range(4)]
for col in levels:
    for ob in col.objects:
        ob.location.z = 8.287


def link(path):
    with bpy.data.libraries.load(str(Path(path).resolve()), link=True) as (_, dst):
        dst.collections = ["10_LOD0"]
    scene.collection.children.link(dst.collections[0])
    return dst.collections[0]


terminal = link(sys.argv[-2])
old = link(sys.argv[-1])
bpy.context.view_layer.update()
assert (
    abs(
        max(
            (ob.matrix_world @ v.co).z
            for ob in terminal.objects
            if "TerracePavers" in ob.name
            for v in ob.data.vertices
        )
        - 8.287
    )
    < 1e-5
)
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.render.resolution_x = 900
scene.render.resolution_y = 480
scene.world = bpy.data.worlds.new("Sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get("Background")
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.angle = 0.26
sun.rotation_euler = Vector((0.52, 0.78, -0.85)).to_track_quat("-Z", "Y").to_euler()
scene.cycles.samples = 7
scene.render.resolution_x = 960
scene.render.resolution_y = 540
for name, eye, target, lens, options in [
    ("deck", (-16.7, 8.87, 9.91), (-6.9, 5.85, 8.95), 22, [-2, -1, 0]),
    ("edge", (-15.5, 6.82, 9.34), (-10.1, 5.85, 8.34), 34, [-1, 0]),
    ("door", (-16.9, -1.62, 9.88), (-9.28, 4.6, 8.78), 26, [-1, 0]),
    ("overview", (-20, 21, 20), (-3, 5, 8.5), 29, [0, 1, 2, 3]),
]:
    cam.location = eye
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = lens
    for time in ["day", "night"] if name in ("deck", "edge") else ["day"]:
        sun.data.energy, sky.inputs[0].default_value = (
            (0.64, (0.52, 0.61, 0.78, 1))
            if time == "day"
            else (0, (0.036, 0.052, 0.095, 1))
        )
        for opt in options:
            old.hide_render = opt != -1
            for i, col in enumerate(levels):
                col.hide_render = col.hide_viewport = i != opt
            scene.render.filepath = str(out / f"{name}-{time}-{opt}.png")
            bpy.ops.render.render(write_still=True)
