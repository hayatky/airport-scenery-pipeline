# SPDX-License-Identifier: GPL-3.0-or-later
"""Neutral exterior study. Temporary apron and horizon are not export inputs."""

import math
import random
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
flat(0, -23, -0.04, 109, 89, slab)
flat(0, -71, -0.03, 112, 7, asphalt)


def local(e, n, z):
    a = math.radians(-48)
    return Vector(
        (e * math.cos(a) - n * math.sin(a), e * math.sin(a) + n * math.cos(a), z)
    )


turn = math.radians(-53)
flat(*local(-63, -239, -0.02), 190, 141, slab, turn)
flat(*local(-43, -166, -0.05), 230, 5, asphalt, turn)
woods = [
    swatch("Horizon", (0.049 + i * 0.005, 0.082 + i * 0.007, 0.060 + i * 0.004))
    for i in range(4)
]
rng = random.Random(121)
for _ in range(135):
    pos = local(rng.uniform(-750, 750), rng.uniform(535, 640), 0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=pos)
    ob = bpy.context.object
    ob.scale = (rng.uniform(11, 24), 17, rng.uniform(9, 17))
    ob.data.materials.append(rng.choice(woods))
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.angle = 0.19
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.clip_end = 3500
for name, eye, lens, level in [
    ("deck", local(-72, -305, 10.2), 116, 1),
    ("apron", local(-65, -215, 5.8), 36, 1),
    ("approach", local(660, 194, 61), 70, 2),
    ("detail", (-69, -74, 5), 30, 0),
    ("roof", (80, -106, 106), 36, 0),
    ("far", local(660, 194, 61), 70, 3),
    ("dusk", local(-72, -305, 10.2), 116, 1),
]:
    for i in range(4):
        c = bpy.data.collections[f"{i + 1}0_LOD{i}"]
        c.hide_viewport = c.hide_render = i != level
    cam.location = eye
    cam.rotation_euler = (
        (Vector((0, 0, 6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = lens
    night = name == "dusk"
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
        (0.072, 0.093, 0.164, 1) if night else (0.68, 0.79, 0.91, 1)
    )
    sun.rotation_euler = (
        Vector((0.72, 0.23, -0.34) if night else (-0.36, 0.72, -0.88))
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    sun.data.energy = 0.15 if night else 2.2
    sun.data.color = (1, 0.53, 0.24) if night else (1, 0.934, 0.86)
    scene.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)
