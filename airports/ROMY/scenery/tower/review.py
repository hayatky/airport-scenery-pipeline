# SPDX-License-Identifier: GPL-3.0-or-later
"""Render only in memory. Never save the preview lighting or reference objects."""

import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from extract import DESIGN, INCLUDE, MIXED  # noqa: E402

work = Path(bpy.data.filepath).parent
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 10
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 8
scene.render.resolution_x = 640
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.world = bpy.data.worlds.new("Sky")
if scene.world.node_tree is None:
    scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get("Background")
bpy.ops.object.camera_add(location=(36, 65, 36))
camera = scene.camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.ortho_scale = 36
camera.rotation_euler = (
    (Vector((0, 0, 15.4)) - camera.location).to_track_quat("-Z", "Y").to_euler()
)
bpy.ops.object.light_add(type="SUN", location=(0, 0, 50))
sun = bpy.context.object
sun.rotation_euler = Vector((0.3, -0.85, -0.83)).to_track_quat("-Z", "Y").to_euler()
sun.data.angle = 0.09
bpy.ops.mesh.primitive_plane_add(size=500)
ground = bpy.context.object
mat = bpy.data.materials.new("Ground")
mat.diffuse_color = (0.29, 0.33, 0.36, 1)
ground.data.materials.append(mat)


def render(name, power=3.3, ambient=(0.48, 0.64, 0.84), warm=(1, 0.91, 0.78)):
    sun.data.energy = power
    sun.data.color = warm
    sky.inputs[0].default_value = (*ambient, 1)
    scene.render.filepath = str(work / f"{name}.png")
    bpy.ops.render.render(write_still=True)


cols = [bpy.data.collections[f"{i + 1}0_LOD{i}"] for i in range(4)]
render("day")
render("dusk", 1.1, (0.086, 0.114, 0.23), (1, 0.46, 0.22))
render("night", 0.042, (0.009, 0.016, 0.037))
for i in range(1, 4):
    cols[i - 1].hide_render = True
    cols[i].hide_render = False
    render(f"lod{i}")
cols[-1].hide_render = True
with bpy.data.libraries.load(str(HERE.parents[1] / "model/ROMY.blend")) as (src, dst):
    dst.objects = sorted(INCLUDE)
for obj in dst.objects:
    scene.collection.objects.link(obj)
    obj.hide_render = False
    if obj.name == MIXED:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.delete(
            bm,
            geom=[v for v in bm.verts if (obj.matrix_world @ v.co).x <= -37],
            context="VERTS",
        )
        bm.to_mesh(obj.data)
        bm.free()
    obj.location -= Vector(DESIGN["center_world_m"])
render("reference")
for obj in dst.objects:
    obj.hide_render = True
cols[0].hide_render = False
camera.data.ortho_scale = 17
camera.location = (32, 65, 26)
camera.rotation_euler = (
    (Vector((0, 0, 24.25)) - camera.location).to_track_quat("-Z", "Y").to_euler()
)
scene.render.resolution_x, scene.render.resolution_y = 1120, 630
render("cab")
camera.location = (36, 65, 36)
camera.data.ortho_scale = 36
camera.rotation_euler = (
    (Vector((0, 0, 15.4)) - camera.location).to_track_quat("-Z", "Y").to_euler()
)
scene.render.resolution_x, scene.render.resolution_y = 800, 1200
checker = bpy.data.images.new("Grid", width=2048, height=2048)
checker.generated_type = "COLOR_GRID"
for obj in cols[0].objects:
    tree = obj.active_material.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].links[0].from_node.image = checker
    shader.inputs["Emission Strength"].default_value = 0
render("checker")

# Diagnostic override only. The saved asset never contains procedural nodes.
diagnostic = bpy.data.materials.new("Orientation")
if diagnostic.node_tree is None:
    diagnostic.use_nodes = True
tree = diagnostic.node_tree
geometry = tree.nodes.new("ShaderNodeNewGeometry")
wire = tree.nodes.new("ShaderNodeWireframe")
wire.inputs["Size"].default_value = 0.015
mix = tree.nodes.new("ShaderNodeMixRGB")
mix.inputs[1].default_value = (0.07, 0.24, 0.81, 1)
mix.inputs[2].default_value = (1, 0.015, 0.01, 1)
tree.links.new(geometry.outputs["Backfacing"], mix.inputs[0])
edges = tree.nodes.new("ShaderNodeMixRGB")
edges.inputs[2].default_value = (0.002, 0.002, 0.002, 1)
tree.links.new(mix.outputs[0], edges.inputs[1])
tree.links.new(wire.outputs[0], edges.inputs[0])
tree.links.new(edges.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
for obj in cols[0].objects:
    obj.data.materials[0] = diagnostic
render("orientation")
