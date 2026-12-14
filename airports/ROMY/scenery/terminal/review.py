# SPDX-License-Identifier: GPL-3.0-or-later
"""Render only in memory. Never save the preview lighting or reference objects."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
spec = json.loads((HERE / "spec.json").read_text())
work = Path(bpy.data.filepath).parent
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.max_bounces = 5
scene.cycles.transparent_max_bounces = 12
scene.cycles.use_denoising = True
scene.cycles.sample_clamp_indirect = 5
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
views = ["01_Terminal", "02_Airside", "03_PorteCochere", "10_Entrance"]
with bpy.data.libraries.load(str(HERE.parents[1] / "model/ROMY.blend")) as (src, dst):
    dst.objects = [*views, "Sun"]
    dst.worlds = [w for w in src.worlds if "Miyako" in w]
scene.world = dst.worlds[0]
for obj in dst.objects:
    scene.collection.objects.link(obj)
    obj.location -= Vector(spec["design"]["center_world_m"])
sun = bpy.data.objects["Sun"]
cols = [bpy.data.collections[f"{i + 1}0_LOD{i}"] for i in range(4)]
bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 0, -0.002))
ground = bpy.context.object
mat = bpy.data.materials.new("Ground")
if mat.node_tree is None:
    mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.31,
    0.31,
    0.31,
    1,
)
ground.data.materials.append(mat)


def render(name, view=0):
    scene.camera = bpy.data.objects[views[view]]
    scene.render.filepath = str(work / f"{name}.png")
    bpy.ops.render.render(write_still=True)


for i in (3, 2, 0, 1):
    render(views[i], i)
if "--draft" in sys.argv:
    sys.exit(0)
scene.render.resolution_x = 1120
scene.render.resolution_y = 630
day = scene.world
scene.world = bpy.data.worlds.new("Night")
if scene.world.node_tree is None:
    scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
    0.022,
    0.034,
    0.072,
    1,
)
sun.data.energy = 0.09
for mat in bpy.data.materials:
    if mat.name.endswith("_Trim"):
        mat.node_tree.nodes["Principled BSDF"].inputs[
            "Emission Strength"
        ].default_value = 10
render("night", 2)
render("apron_night", 1)
scene.world = day
sun.data.energy = 3.7
bpy.data.materials["M_ROMY_Terminal_Trim"].node_tree.nodes["Principled BSDF"].inputs[
    "Emission Strength"
].default_value = 1
for i, col in enumerate(cols):
    for other in cols:
        other.hide_render = other != col
    render(f"lod{i}")
cols[-1].hide_render = True
cols[0].hide_render = False
checker = bpy.data.images.new("Grid", width=2048, height=2048)
checker.generated_type = "COLOR_GRID"
for material in {m for obj in cols[0].objects for m in obj.data.materials}:
    tree = material.node_tree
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
    for i in range(len(obj.data.materials)):
        obj.data.materials[i] = diagnostic
render("orientation")
