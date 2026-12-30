# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed exposure OBJ preview only. Watts are not an XP calibration."""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

term, pack, w = map(Path, sys.argv[-3:])
w.mkdir(parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 6
scene.cycles.use_denoising = True
scene.render.resolution_x = 768
scene.render.resolution_y = 480
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new("Sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get("Background")


def obj(path):
    data = path.read_text().splitlines()
    v = [list(map(float, row.split()[1:])) for row in data if row.startswith("VT ")]
    ix = [
        int(k)
        for row in data
        if row.startswith(("IDX ", "IDX10 "))
        for k in row.split()[1:]
    ]
    count = int(next(row for row in data if row.startswith("TRIS ")).split()[2])
    m = bpy.data.meshes.new(path.stem)
    m.from_pydata(
        [(a[0], -a[2], a[1]) for a in v],
        [],
        [ix[i : i + 3][::-1] for i in range(0, count, 3)],
    )
    m.update()
    uv = m.uv_layers.new()
    for loop in m.loops:
        uv.data[loop.index].uv = v[loop.vertex_index][-2:]
    ob = bpy.data.objects.new(path.stem, m)
    scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(path.stem)
    mat.use_nodes = True
    tree = mat.node_tree
    bs = tree.nodes.get("Principled BSDF")
    for tag, slot in [("TEXTURE", "Base Color"), ("TEXTURE_LIT", "Emission Color")]:
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(
            str(
                path.parent
                / next(row.split()[1] for row in data if row.startswith(tag + " "))
            )
        )
        tree.links.new(node.outputs[0], bs.inputs[slot])
        if tag == "TEXTURE" and "Glass" in path.stem:
            tree.links.new(node.outputs[1], bs.inputs["Alpha"])
    m.materials.append(mat)
    return ob


for path in (term / "off").rglob("*.obj"):
    obj(path)
bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, -0.005))
floor = bpy.context.object
mat = bpy.data.materials.new("local grade")
mat.diffuse_color = (0.10, 0.11, 0.10, 1)
floor.data.materials.append(mat)
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.rotation_euler = Vector((-0.52, 0.48, -1)).to_track_quat("-Z", "Y").to_euler()
sun.data.angle = 0.10
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.lens = 24
scene.view_settings.exposure = 0
scene.cycles.seed = 40
scene.cycles.max_bounces = 2
extras = []
for light in json.loads((pack / "lights.json").read_text()):
    data = bpy.data.lights.new(light["name"], "SPOT")
    ob = bpy.data.objects.new(light["name"], data)
    scene.collection.objects.link(ob)
    ob.location = light["pos"]
    ob.rotation_euler = Vector(light["direction"]).to_track_quat("-Z", "Y").to_euler()
    data.color = light["color"]
    data.spot_size = math.radians(light["angle"])
    data.spot_blend = 0.55
    data.shadow_soft_size = 0.08
    data.use_custom_distance = True
    data.cutoff_distance = light["throw"]
    data.use_shadow = False
    extras.append((data, light["preview_W"]))

for view, eye, target in [
    ("eye", (-20.8, -24.8, 1.60), (-16.3, -18.7, 1.33)),
    ("wall", (-16.65, -12.0, 1.754), (-16.65, -15.2, 1.12)),
    ("roof", (-18, -22.2, 5.45), (-15.4, -18.8, 3.95)),
]:
    cam.location = eye
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    for night in [True, False] if view == "eye" else [True]:
        sky.inputs[0].default_value = (
            (0.010, 0.014, 0.024, 1) if night else (0.56, 0.71, 1, 1)
        )
        sun.data.energy = 0 if night else 3
        for m in bpy.data.materials:
            if (
                m.node_tree
                and (bs := m.node_tree.nodes.get("Principled BSDF"))
                and bs.inputs["Emission Color"].is_linked
            ):
                bs.inputs["Emission Strength"].default_value = 1 if night else 0
        for enabled in (False, True):
            for data, power in extras:
                data.energy = power if enabled and night else 0
            scene.render.filepath = str(
                w
                / (
                    view
                    + ("-night" if night else "-day")
                    + ("-on" if enabled else "-off")
                    + ".png"
                )
            )
            bpy.ops.render.render(write_still=True)
