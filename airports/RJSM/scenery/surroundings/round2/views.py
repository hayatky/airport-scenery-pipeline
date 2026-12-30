# SPDX-License-Identifier: GPL-3.0-or-later
"""Render only. None of the temporary ground, tall mass or diagnostics is saved."""

from pathlib import Path

import bpy
from mathutils import Vector

out = Path(bpy.data.filepath).parent / "views"
out.mkdir()
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 5
s.cycles.max_bounces = 3
s.cycles.use_denoising = True
s.render.resolution_x = 1120
s.render.resolution_y = 490
s.render.resolution_percentage = 100
s.world = bpy.data.worlds.new("Sky")
s.world.use_nodes = True
sky = s.world.node_tree.nodes.get("Background").inputs[0]


def proxy(x, y, z, w, d, h, rgb):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    obj = bpy.context.object
    obj.scale = (w, d, h)
    m = bpy.data.materials.new("Preview")
    m.use_nodes = True
    m.node_tree.nodes.get("Principled BSDF").inputs[0].default_value = (*rgb, 1)
    obj.data.materials.append(m)
    return obj


proxy(0, 0, -0.11, 5000, 5000, 0.2, (0.31, 0.33, 0.34))
backdrop = [
    proxy(0.7, 48.1, 6.2, 25.4, 90.5, 12.5, (0.24, 0.24, 0.27)),
    proxy(0.7, 48.1, 12.47, 26.3, 91, 0.46, (0.14, 0.155, 0.17)),
    proxy(13.5, 48.1, 10.24, 0.62, 90.6, 0.57, (0.13, 0.15, 0.18)),
]
for y in (3.27, 33.1, 63.1, 92.93):
    backdrop.append(proxy(13.41, y, 5.36, 0.73, 0.68, 10.77, (0.14, 0.16, 0.18)))

bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.angle = 0.14
bpy.ops.object.camera_add()
camera = s.camera = bpy.context.object
camera.data.clip_end = 4000
deck = (151, -227, 10.2)


def shot(name, lod, eye, lens, context=False, night=False, aim=(0, 0, 2.9)):
    for obj in backdrop:
        obj.hide_render = not context
    for i in range(4):
        c = bpy.data.collections[f"{i + 1}0_LOD{i}"]
        c.hide_viewport = c.hide_render = i != lod
    camera.location = eye
    camera.rotation_euler = (
        (Vector(aim) - camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    camera.data.lens = lens
    sky.default_value = (0.028, 0.039, 0.079, 1) if night else (0.65, 0.74, 0.89, 1)
    sun.rotation_euler = (
        Vector((0.65 if name == "reverse" else -0.55, 0.58, -0.68))
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    sun.data.energy = 0.065 if night else 2.4
    sun.data.color = (0.66, 0.74, 1) if night else (1, 0.93, 0.84)
    s.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)


shot("front", 0, (6, -32, 3.4), 39)
shot("reverse", 0, (-21, -26, 8), 32)
shot("roof", 0, (9, -18, 22), 22)
shot("joint", 0, (13, -8, 2.2), 44, aim=(9, -2.5, 3.71))
shot("night", 0, (6, -32, 3.4), 39, night=True)
for i in range(4):
    shot(f"lod{i}", i, (23, -42, 7), 56)
for name, level in [("without", -1), ("with", 2), ("dark", 2)]:
    shot(name, level, deck, 96, True, name == "dark", (0, 38, 5))
for level in (2, 3):
    shot(f"far{level}", level, (365, -550, 36), 96, True, False, (0, 38, 5))

mat = bpy.data.materials["M_RJSM_LowWing_Opaque"]
nodes = mat.node_tree.nodes
link = mat.node_tree.links.new
surf = nodes.get("Material Output").inputs[0]
emit = nodes.new("ShaderNodeEmission")
link(emit.outputs[0], surf)
check = nodes.new("ShaderNodeTexChecker")
check.inputs["Scale"].default_value = 120
link(nodes.new("ShaderNodeTexCoord").outputs["UV"], check.inputs[0])
link(check.outputs[0], emit.inputs[0])
shot("checker", 0, (13, -28, 15), 32)
mix = nodes.new("ShaderNodeMixRGB")
mix.inputs[1].default_value = (0.055, 0.24, 0.88, 1)
mix.inputs[2].default_value = (1, 0, 0, 1)
link(nodes.new("ShaderNodeNewGeometry").outputs["Backfacing"], mix.inputs[0])
link(mix.outputs[0], emit.inputs[0])
shot("orientation", 0, (14, -28, 11), 32)
shot("rear", 0, (-14, 28, 11), 32)
