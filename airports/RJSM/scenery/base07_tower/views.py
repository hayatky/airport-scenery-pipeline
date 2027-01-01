# SPDX-License-Identifier: GPL-3.0-or-later
"""Neutral exterior study. Temporary apron and horizon are not export inputs."""

from pathlib import Path

import bpy
from mathutils import Vector

out = Path(bpy.data.filepath).parent
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 6
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.render.resolution_x = 1400
scene.render.resolution_y = 660
scene.world = bpy.data.worlds.new("North")
scene.world.use_nodes = True


def swatch(name, c):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.get("Principled BSDF").inputs[0].default_value = (*c, 1)
    return m


def flat(x, y, z, w, d, m, angle=0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z))
    ob = bpy.context.object
    ob.scale = (w, d, 1)
    ob.rotation_euler.z = angle
    ob.data.materials.append(m)


grass = swatch("Grass", (0.19, 0.22, 0.132))
slab = swatch("Concrete", (0.4, 0.42, 0.406))
asphalt = swatch("Contrast", (0.16, 0.179, 0.19))
flat(0, 0, -0.18, 4000, 4000, grass)
flat(0, 6, -0.04, 210, 130, slab)
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.angle = 0.19
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.clip_end = 12500
shots = [
    ("head", (12, 23, 23), 46, 0),
    ("foot", (8, 16, 2), 34, 0),
    *[(f"lod{i}", (29, 79, 8), 38, i) for i in range(4)],
    ("near", (15, 77, 4), 32, 0),
    ("night", (15, 77, 4), 32, 0),
    ("air", (-39, 83, 49), 39, 1),
    ("roof", (-14, 21, 53), 30, 1),
    ("mid", (0, 260, 55), 45, 2),
    ("far", (0, 260, 55), 45, 3),
    ("taxi", (24, 290, 4), 28.25, 1),
]
for name, eye, lens, level in shots:
    for i in range(4):
        c = bpy.data.collections[f"{i + 1}0_LOD{i}"]
        c.hide_viewport = c.hide_render = i != level
    cam.location = eye
    cam.rotation_euler = (
        (
            Vector((0, 0, 25 if name == "head" else 2.7 if name == "foot" else 14))
            - cam.location
        )
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    cam.data.lens = lens
    night = name.endswith("night")
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
        (0.072, 0.093, 0.164, 1) if night else (0.68, 0.79, 0.91, 1)
    )
    sun.rotation_euler = (
        Vector((0.72, 0.23, -0.34) if night else (-0.52, -0.72, -0.72))
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    sun.data.energy = 0.15 if night else 2.2
    sun.data.color = (1, 0.53, 0.24) if night else (1, 0.934, 0.86)
    scene.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)
