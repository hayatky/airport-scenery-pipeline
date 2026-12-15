"""Bake gate-specific static meshes and render an extended side elevation."""

import json
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.RJNW.scenery._common.scene import save_blend

work = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
gates = json.loads(
    Path(__file__).with_name("manifest.json").read_text(encoding="utf-8")
)["placement"]["instances"]


def pose(length, yaw):
    bpy.ops.wm.open_mainfile(filepath=str(work / "RJNW_Jetway.blend"))
    pivot = Matrix.Translation((0, 11, 0))
    rotation = pivot @ Matrix.Rotation(radians(-yaw), 4, "Z") @ pivot.inverted()
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        name = ob.name.split("_")[2]
        if name.startswith(("Foundation", "Vestibule", "Curtain", "Rotunda", "Inner")):
            continue
        travel = (length - 11) * (0.5 if name.startswith("Middle") else 1)
        motion = Matrix.Translation((0, travel, 0))
        if name.startswith(("Cab", "Hood")):
            motion = motion @ rotation
        ob.data.transform(motion)
        ob.data.update()
    bpy.context.view_layer.update()


for gate in gates:
    pose(gate["length_m"], gate["cab_heading"] - gate["heading"])
    save_blend(work / f"RJNW_Jetway_Gate{gate['gate']}.blend")


pose(23, -18)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 18
scene.render.resolution_x = 1750
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
bpy.ops.object.camera_add(location=(-32, 20, 9))
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = 29
cam.rotation_euler = (
    (Vector((0, 11.6, 3.55)) - cam.location).to_track_quat("-Z", "Y").to_euler()
)
bpy.ops.object.light_add(type="SUN", rotation=(0.9, -0.8, 0))
bpy.context.object.data.energy = 3.4
bpy.context.object.data.angle = 0.12
scene.world = bpy.data.worlds.new("Sky")
if not scene.world.node_tree:
    scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
    0.64,
    0.74,
    0.94,
    1,
)
bpy.ops.mesh.primitive_plane_add(size=120)
bpy.context.object.data.materials.append(bpy.data.materials.new("Apron"))
bpy.context.object.active_material.diffuse_color = (0.29, 0.29, 0.31, 1)
scene.render.filepath = str(work / "extended.png")
bpy.ops.render.render(write_still=True)
