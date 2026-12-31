# SPDX-License-Identifier: GPL-3.0-or-later
"""Neutral exterior study. Temporary apron and horizon are not export inputs."""

import sys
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
flat(0, 52, -0.04, 160, 190, slab)
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.angle = 0.19
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.clip_end = 12500
shots = [
    ("near", (45, 160, 6), 43, 0),
    ("night", (45, 160, 6), 43, 0),
    ("air", (-90, 160, 80), 43, 1),
    ("airnight", (-90, 160, 80), 43, 1),
    ("side", (92, 73, 9), 30, 0),
    ("back", (-65, -108, 34), 32, 1),
    ("mid", (140, 409, 45), 58, 2),
    ("far", (140, 409, 45), 58, 3),
]
if "--transition" in sys.argv:
    scene.render.resolution_x = 2560
    scene.render.resolution_y = 1440
    scene.render.use_border = scene.render.use_crop_to_border = True
    scene.render.border_min_x, scene.render.border_max_x = 0.45, 0.55
    scene.render.border_min_y, scene.render.border_max_y = 0.45, 0.55
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    shots = [
        (
            f"d{d}_{i}",
            Vector((0.86, 0.5, 0.09)).normalized() * d + Vector((0, 0, 8)),
            28.254,
            i,
        )
        for d in (1000, 2000, 3300, 8000)
        for i in (2, 3)
    ]
for name, eye, lens, level in shots:
    for i in range(4):
        c = bpy.data.collections[f"{i + 1}0_LOD{i}"]
        c.hide_viewport = c.hide_render = i != level
    cam.location = eye
    cam.rotation_euler = (
        (Vector((0, 0, 8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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
