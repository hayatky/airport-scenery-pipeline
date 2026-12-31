# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender: temporary test markings, not part of either output."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
out.mkdir(exist_ok=False)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 2
scene.cycles.transparent_max_bounces = 4
scene.render.resolution_percentage = 100
scene.render.resolution_x = 960
scene.render.resolution_y = 512
scene.world = bpy.data.worlds.new("Sky")
scene.world.use_nodes = True
for i in range(4):
    bpy.data.collections[f"{i + 1}0_LOD{i}"].hide_render = i != 0
with bpy.data.libraries.load(str(out.parent / "projection.blend"), link=True) as (
    _,
    loaded,
):
    loaded.objects = ["SouthTone"]
patch = loaded.objects[0]
scene.collection.objects.link(patch)
test = bpy.data.collections.new("Comparison")
scene.collection.children.link(test)
bpy.context.view_layer.active_layer_collection = (
    bpy.context.view_layer.layer_collection.children[test.name]
)


def strip(x, y, z, w, h, color):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z))
    o = bpy.context.object
    o.scale = (w, h, 1)
    m = bpy.data.materials.new("Diagnostic")
    m.use_nodes = True
    m.node_tree.nodes.get("Principled BSDF").inputs[0].default_value = (*color, 1)
    o.data.materials.append(m)


strip(0, 40, -0.05, 1000, 1000, (0.33, 0.35, 0.34))
for y in range(32, 120, 6):
    strip(0, y, -0.043, 200, 0.038, (0.105, 0.12, 0.11))
for x in range(-66, 68, 6):
    strip(x, 75, -0.04, 0.038, 102, (0.105, 0.12, 0.11))
strip(0, 48, -0.031, 150, 0.25, (0.97, 0.65, 0.014))
strip(-6, 75, -0.027, 0.48, 51, (0.015, 0.017, 0.014))
strip(-6, 75, -0.022, 0.24, 51, (0.95, 0.65, 0.01))
for x in range(-45, 46, 6):
    strip(x, 69, -0.016, 3, 0.36, (0.94, 0.94, 0.94))
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.rotation_euler = (0.4, 0.45, 0)
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
for name, eye, target, night in [
    ("wide", (18, 124, 33), (0, 49, 2), False),
    ("low", (4, 91, 3), (-3, 65, 0), False),
    ("dusk", (4, 91, 3), (-3, 65, 0), True),
]:
    cam.location = eye
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = 31
    sun.data.energy = 0.11 if night else 2.1
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
        (0.065, 0.084, 0.15, 1) if night else (0.64, 0.77, 0.92, 1)
    )
    for enabled in (False, True):
        scene.collection.objects.link(
            patch
        ) if enabled else scene.collection.objects.unlink(patch)
        scene.render.filepath = str(out / f"{name}{int(enabled)}.png")
        bpy.ops.render.render(write_still=True)
