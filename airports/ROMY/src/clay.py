"""Inspect form in a neutral environment without changing the saved model."""

import bpy
from pathlib import Path
from mathutils import Vector

scene = bpy.context.scene
for ob in scene.objects:
    if ob.type == "LIGHT" or ob.get("ROMY_section") in {"80", "81", "82", "83"}:
        ob.hide_render = True
scene.world = bpy.data.worlds.new("Inspection background")
scene.world.color = (0.77, 0.77, 0.77)
sun = bpy.data.lights.new("Inspection light", "SUN")
sun.energy = 2.41
sun.angle = 0.12
key = bpy.data.objects.new("Inspection sun", sun)
scene.collection.objects.link(key)
key.rotation_euler = Vector((-0.74, -0.51, -1)).to_track_quat("-Z", "Y").to_euler()
m = bpy.data.materials.new("Matte inspection surface")
m.diffuse_color = (0.48, 0.48, 0.48, 1)
m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.91
scene.view_layers[0].material_override = m
for camera in scene.objects:
    if camera.type == "CAMERA":
        camera["EV"] = 0.26
exec(Path(__file__).with_name("render.py").read_text())
