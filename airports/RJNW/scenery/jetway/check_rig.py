"""Measure the evaluated rig and the baked parked poses, without saving."""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

w = Path(sys.argv[-1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(w / "RJNW_Jetway_Rig.blend"))
rig = bpy.data.objects["RJNW_Rig"]
bones = rig.pose.bones
for lod in range(4):
    bpy.data.collections[f"{lod + 1}0_LOD{lod}"].hide_viewport = False
for angle in (-60, 60, 0):
    bones["Rotation_Base"].matrix_basis = Matrix.Rotation(math.radians(angle), 4, "Y")
    bpy.context.view_layer.update()
    for lod in range(4):
        panel = bpy.data.objects[f"RJNW_Jetway_Curtain_LOD{lod}"]
        evaluated = panel.evaluated_get(bpy.context.evaluated_depsgraph_get())
        turn = Matrix.Rotation(math.radians(angle), 3, "Z")
        for v in panel.data.vertices:
            actual = evaluated.matrix_world @ evaluated.data.vertices[v.index].co
            assert (actual - (v.co + turn @ v.co) * 0.5).length < 1e-4
        for part, expected in (
            ("Vestibule", 0),
            ("Rotunda", angle),
            ("InnerFrame", angle),
        ):
            obj = bpy.data.objects[f"RJNW_Jetway_{part}_LOD{lod}"]
            obj = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
            assert (
                obj.matrix_world @ Vector((0, 1, 0))
                - Matrix.Rotation(math.radians(expected), 3, "Z") @ Vector((0, 1, 0))
            ).length < 1e-4, (obj.name, angle, obj.matrix_world)
for length in (10.64, 11, 11.63, 23):
    for i in (1, 2):
        bones[f"Tunnel_Extension_{i}"].location.z = -(length - 11) / 2
    bpy.context.view_layer.update()
    print(length, tuple(bones["Pivot"].head), tuple(bones["Wheels_Ground"].head))
    assert (bones["Pivot"].head - Vector((0, length, 4))).length < 1e-4
    assert (bones["Wheels_Ground"].head - Vector((0, length - 3, 0))).length < 1e-4
for i in (1, 2):
    bones[f"Tunnel_Extension_{i}"].location.z = 0
bpy.context.view_layer.update()
for obj in bpy.data.collections["10_LOD0"].objects:
    assert all(
        abs(k - v) < 0.0001
        for row1, row2 in zip(obj.matrix_world, Matrix.Identity(4), strict=True)
        for k, v in zip(row1, row2, strict=True)
    ), obj.name
# Simulate an apron step in the parent-relative Y channel used by the IK solver.
for delta in (-0.20, 0.20, 0.0):
    bones["Wheels_Elevation"].location.y = delta
    bpy.context.view_layer.update()
    assert abs(bones["Wheels_Ground"].head.z - delta) < 1e-5
    assert abs(bones["Contact"].head.z - 4) < 1e-5
    for lod in range(4):
        for side in ("Left", "Right"):
            wheel = bpy.data.objects[f"RJNW_Jetway_Wheel{side}_LOD{lod}"]
            bottom = min((wheel.matrix_world @ v.co).z for v in wheel.data.vertices)
            # Coarser tyre polygons can miss the tangent by up to 14 mm.
            assert abs(bottom - delta) < (0.014 if lod else 1e-5), (wheel.name, bottom)
for a in bpy.data.actions:
    rig.animation_data.action = a

    def coords(frame, a=a):
        bpy.context.scene.frame_set(frame)
        o = bpy.data.objects[
            "RJNW_Jetway_"
            + ("Hood" if a.name.startswith("Hood") else "WheelLeft")
            + "_LOD0"
        ].evaluated_get(bpy.context.evaluated_depsgraph_get())
        return [o.matrix_world @ v.co for v in o.data.vertices]

    delta = max((u - v).length for u, v in zip(coords(0), coords(25), strict=True))
    print(a.name, delta)
    assert delta > 0.01
    rig.animation_data.action = None
    for b in bones:
        b.matrix_basis = Matrix.Identity(4)
for g in json.loads(Path(sys.argv[-2]).read_text(encoding="utf-8"))["placement"][
    "instances"
]:
    bpy.ops.wm.open_mainfile(filepath=str(w / f"RJNW_Jetway_Gate{g['gate']}.blend"))
    ob = bpy.data.objects["RJNW_Jetway_CabBeacon_LOD0"]
    mid = sum([v.co for v in ob.data.vertices], Vector()) / len(ob.data.vertices)
    assert (
        abs(
            math.degrees(math.atan2(mid.x, mid.y - g["length_m"]))
            + g["heading"]
            - g["cab_heading"]
        )
        < 0.001
    )
    print(g["gate"], tuple(mid))
