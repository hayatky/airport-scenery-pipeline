# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only comparisons against terminal u and F; no default data."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

out = Path(bpy.data.filepath).parent
term, ground = [Path(s).resolve() for s in sys.argv[-2:]]
scene = bpy.context.scene
snow = bpy.data.collections["10_LOD0"]


def load(path, groups):
    with bpy.data.libraries.load(str(path), link=True) as (src, dst):
        assert set(groups) <= set(src.collections)
        dst.collections = groups
    return dst.collections


(terminal,) = load(term, ["10_LOD0"])
scene.collection.children.link(terminal)
floor, *props = load(
    ground, ["Ground", "Street_Hedge_LOD0", "Street_Lamp_LOD0", "Street_Tree_LOD0"]
)
for ob in floor.all_objects:
    if ob.get("layer") not in (
        "Loop",
        "P1",
        "Walk",
        "Verge",
        "Kerb",
        "Edge",
        "CrossDeparture",
        "CrossArrival",
        "Lanes",
        "Gutter",
        "Bays",
        "Path",
        "Bus",
        "Patch",
        "Cover",
        "Drains",
    ):
        continue
    copy = ob.copy()
    copy.location.z = 0.003 * ob["priority"] + (
        0.135 if ob["layer"] in ("Walk", "Verge", "Kerb") else 0
    )
    if ob["layer"] in ("Verge", "Kerb"):
        copy.data = ob.data.copy()
        for v in copy.data.vertices:
            v.co.z -= 0.135 * max(0, 1 - (abs(abs(v.co.x) - 16) - 2) / 1.25)
    scene.collection.objects.link(copy)
for entry in json.loads((ground.parent / "furniture.json").read_text()):
    x, y = entry["x"], entry["y"]
    if abs(x) > 40:
        continue
    for col in props:
        if col.name == "Street_" + entry["asset"] + "_LOD0":
            item = col.objects[0].copy()
            item.hide_render = False
            item.location = (x, y, 0)
            scene.collection.objects.link(item)
bpy.ops.mesh.primitive_plane_add(size=150, location=(0, 0, -0.01))
base = bpy.context.object
mat = bpy.data.materials.new("Neutral")
mat.diffuse_color = (0.09, 0.095, 0.1, 1)
base.data.materials.append(mat)
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.render.resolution_x = 900
scene.render.resolution_y = 480
scene.world = bpy.data.worlds.new("Sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get("Background")
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.angle = 0.26
sun.rotation_euler = Vector((0.52, 0.78, -0.85)).to_track_quat("-Z", "Y").to_euler()
for name, eye, target, lens in [
    ("deck", (-16.7, 8.87, 9.91), (-6.9, 5.85, 8.95), 22),
    ("street", (-16.9, -32.5, 1.65), (-9.1, -27.8, 1.47), 22),
    ("roof", (-30, -33, 12), (-17, -18.4, 3.76), 31),
]:
    cam.location = eye
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = lens
    for time in ("day", "night"):
        sun.data.energy, sky.inputs[0].default_value = (
            (1.45, (0.62, 0.74, 0.93, 1))
            if time == "day"
            else (0, (0.036, 0.052, 0.095, 1))
        )
        for state in ("dry", "snow"):
            snow.hide_render = state == "dry"
            scene.render.filepath = str(out / f"{name}-{time}-{state}.png")
            bpy.ops.render.render(write_still=True)
