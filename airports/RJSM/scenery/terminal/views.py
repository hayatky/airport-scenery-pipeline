"""Diagnostic cameras and light rig. No changes saved to the model."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(bpy.data.filepath).parent
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.render.resolution_percentage = 100
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.world = bpy.data.worlds.new("Sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get("Background")
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
bpy.ops.object.light_add(type="SUN", location=(10, 25, 45))
sun = bpy.context.object
sun.rotation_euler = Vector((-0.66, -0.8, -1)).to_track_quat("-Z", "Y").to_euler()
sun.data.angle = 0.09
bpy.ops.mesh.primitive_plane_add(size=240)
ground = bpy.context.object
mat = bpy.data.materials.new("QA_ground")
mat.diffuse_color = (0.22, 0.23, 0.24, 1)
ground.data.materials.append(mat)
if globals().get("diagnostic_prefix") == "map-":
    ground.hide_render = True
views = {
    "polish": ((11.22, -3.56, 0.56), (14.66, -1.2, 0.46), 32),
    "edge": ((-23.17, -26.45, 1.71), (-14.34, -19.61, 4.46), 30),
    "frame": ((12.44, 17.53, 5.75), (10.66, 14.83, 6.06), 27),
    "plant": ((-33, -22, 14.29), (-12, -10.5, 9.82), 33),
    "arch": ((10.65, -1.54, 1.59), (14.27, -1.77, 1.04), 23),
    "claim": ((16.15, -2.37, 1.63), (16.69, -5.51, 1.75), 13),
    "aisle": ((9.85, 10.61, 5.97), (19.93, 10.68, 5.81), 21),
    "belt": ((12.65, 2.04, 1.59), (14.05, -1.4, 0.77), 27),
    "out": ((16.15, -2.43, 1.58), (16.42, -5.55, 1.64), 17),
    "desk": ((-13.29, -13.36, 1.68), (-11.22, -6.63, 1.978), 24),
    "carousel": ((11.17, 0.72, 1.65), (15.55, -5.4, 1.42), 20),
    "hall": ((15.96, -9.92, 1.62), (16.18, -4.21, 1.35), 25),
    "door": ((-16.65, -19.8, 1.65), (-16.65, -7.4, 1.69), 27),
    "pent": ((-12.67, 11.20, 9.88), (-1.4, 3.51, 11.87), 23),
    "ramp": ((-18.79, -22.01, 1.05), (-16.58, -19.56, 0.15), 25),
    "slope": ((18.96, -21.45, 0.47), (16.56, -19.79, 0.16), 28),
    "path": ((15.38, -22.15, 1.72), (16.74, -17.59, 0.33), 24),
    "ticket": ((-9.1, -12.8, 1.69), (-14.2, -5.8, 1.74), 23),
    "atrium": ((18.1, -9.31, 1.67), (1, -9.31, 1.8), 24),
    "rental": ((6.3, -9.6, 1.62), (17.2, -10.56, 1.71), 23),
    "entry": ((-13.61, -18.28, 1.64), (-12.51, -7.18, 1.71), 24),
    "exit": ((16.41, -18.22, 1.65), (17.61, -5.18, 1.72), 24),
    "roof": ((-10.68, 9.01, 9.84), (-1.4, 3.51, 10.09), 26),
    "rail": ((-15.82, 5.55, 9.91), (-2.51, 11.84, 9.65), 23),
    "close": ((10.32, 10.93, 5.72), (12.12, 12.97, 5.17), 31),
    "kiosk": ((-8.4, -17.63, 1.6), (-9.2, -5.14, 1.71), 27),
    "link": ((22, 26, 6.1), (22, 12, 5.82), 22),
    "deck": ((-4, 64, 5.2), (7, 16, 4.8), 36),
    "rear": ((31, -15, 16), (9, 14, 5), 31),
    "curb": ((-18, -75, 3.4), (0, -14, 5.61), 35),
    "street": ((-37, -31, 1.67), (-14, -15, 5.59), 23),
    "arrivals": ((28, -33, 1.69), (12, -15, 4.7), 30),
    "apron": ((0, 83, 5.1), (0, 15, 5.9), 40),
    "name": ((-8, 23, 10.1), (0, 12.84, 9.46), 35),
    "decktop": ((-41, 56, 41), (0, 4, 3), 32),
    "walk": ((-20, -17.5, 1.6), (-9, -16, 1.79), 21),
    "front": ((5, 57, 4.8), (6, 15, 4.6), 40),
    "angle": ((-6, 32, 1.65), (13, 15, 5), 31),
    "room": ((5, 11.3, 5.99), (19, 11, 5.85), 19),
    "glass": ((8.6, 18, 6.06), (13, 11, 5.8), 27),
    "top": ((-26, 54, 32), (10, 23, 4), 35),
    "gate": ((15, 10, 6), (22, 14, 5.9), 23),
}
for name in sys.argv[sys.argv.index("--") + 1 :]:
    view, time = name.split("-")
    level = int(view[-1]) if view[-1].isdigit() else 0
    for i in range(4):
        bpy.data.collections[f"{i + 1}0_LOD{i}"].hide_render = i != level
    pos, target, lens = views[view.rstrip("0123")]
    cam.data.lens = lens
    cam.location = pos
    cam.rotation_euler = (
        (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    )
    sun.data.energy, sky.inputs[0].default_value = {
        "day": (3, (0.62, 0.8, 1, 1)),
        "dusk": (0.37, (0.16, 0.18, 0.32, 1)),
        "raw": (0, (0, 0, 0, 1)),
        "night": (0, (0.016, 0.024, 0.053, 1)),
    }[time]
    sun.hide_render = time == "raw"
    scene.cycles.max_bounces = 0 if time == "raw" else 4
    scene.render.filepath = str(
        root / (globals().get("diagnostic_prefix", "") + name + ".png")
    )
    bpy.ops.render.render(write_still=True)
