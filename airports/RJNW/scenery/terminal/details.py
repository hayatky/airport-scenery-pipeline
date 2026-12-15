"""Optional architectural close-ups in a disposable Blender scene."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

folder = Path(sys.argv[-1])
folder.mkdir(exist_ok=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 10
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 16
scene.render.resolution_x = 1200
scene.render.resolution_y = 740
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new("Overcast")
if scene.world.node_tree is None:
    scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"].inputs[0]
sky.default_value = (0.72, 0.82, 1, 1)
bpy.ops.object.light_add(type="SUN", rotation=(0.34, -0.23, 0.23))
sun = bpy.context.object.data
sun.energy = 4
sun.angle = 0.045
bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, -0.003))
mat = bpy.data.materials.new("Apron")
mat.diffuse_color = (0.28, 0.29, 0.30, 1)
bpy.context.object.data.materials.append(mat)
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object


def shot(name, eye, target, lens):
    cam.location = eye
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = lens
    scene.render.filepath = str(folder / f"{name}.png")
    bpy.ops.render.render(write_still=True)


shot("atrium", (-0.8, 0, 1.72), (-19, 0, 7.0), 19)
shot("checkin", (14.1, 17.35, 1.65), (18.5, 9, 1.95), 23)
shot("roof", (32, -46, 46), (0, 0, 17.7), 32)
shot("lounge", (-32, -17.43, 6.54), (-16, -14.05, 6.45), 26)
shot("terrace", (-13, -19.12, 11.42), (-3, -20.64, 11.17), 24)
shot("apron", (47, -86, 4.5), (5, -4, 8.7), 32)
shot("entrance", (9.6, 89, 1.81), (2, 17, 8.8), 27)
shot("curb", (-13, 33, 1.76), (-1, 20, 3.52), 22)
sky.default_value = (0.015, 0.024, 0.058, 1)
sun.energy = 0.04
shot("east", (41, 43, 1.72), (24, 19, 3.4), 25)
shot("parking", (17, 74, 1.83), (7.9, 31, 4.7), 26)
