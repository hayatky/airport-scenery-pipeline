# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the evaluated Miyako IK rig in Blender, without saving the poses."""

import json
import sys
from math import radians, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.ROMY.scenery.jetway.msfs_bounds import PANELS
from airports.ROMY.scenery.jetway.msfs_layout import (
    A320_L1,
    BRIDGES,
    PIVOT_M,
    TERMINAL_M,
    WHEEL_GROUND,
)


def check(work, bridge):
    name = bridge.config()["asset"]
    bpy.ops.wm.open_mainfile(filepath=str(work / f"{name}_Rig.blend"), load_ui=False)
    rig = bpy.data.objects["ROMY_Rig"]
    bones = rig.pose.bones
    for i in range(4):
        bpy.data.collections[f"{i + 1}0_LOD{i}"].hide_viewport = False
    graph = bpy.context.evaluated_depsgraph_get()

    def coords(part, lod):
        if part == "Hood" and lod < 3:
            return [v for key in PANELS for v in coords("Hood_" + key, lod)]
        obj = bpy.data.objects[f"{name}_{part}_LOD{lod}"].evaluated_get(graph)
        return [obj.matrix_world @ v.co for v in obj.data.vertices]

    def rotate(bone, angle, axis="Y"):
        bones[bone].matrix_basis = Matrix.Rotation(radians(angle), 4, axis)

    results = []
    rest = 11 + bridge.extra
    maximum = 23 + 3 * bridge.extra
    rest_ground, nominal_ground = WHEEL_GROUND[bridge.number]
    # Candidate 02 last reattachment, pivot Y and ground-lock Y reported by SimConnect.
    pivot_height, ground = {
        1: (3.285, -0.2860),
        2: (3.3241, -0.2787),
        3: (3.3645, -0.2316),
    }[bridge.number]
    for length, yaw, cab, pitch, terrain in [
        (rest, 0, 0, 0, rest_ground),
        (*bridge.reach(4.99, 2.02, pivot_height).values(), ground),
        (*bridge.reach(*A320_L1).values(), nominal_ground),
        # MAX 8 measured horizontal offset, nominal door height.
        (*bridge.reach(12.15, 1.74).values(), nominal_ground),
        (rest - 0.36, 60, 0, 0, -0.2),
        ((rest + maximum) / 2, -30, -45, -2, 0.2),
        (maximum, -60, -95, 0, 0),
        (maximum, 60, 95, 0, 0),
        (*bridge.reach(*A320_L1).values(), 0),
        *((*bridge.reach(f).values(), 0) for f in (8.5, 10, 13)),
    ]:
        assert (
            rest - 0.361 <= length <= maximum
            and abs(yaw) <= 60
            and abs(pitch) <= 8
            and abs(cab) <= 95
        )
        rotate("Rotation_Base", -yaw)
        rotate("Bridge_Pitch", pitch, "X")
        rotate("Cabin_Rotation", -cab)
        rotate("Wheels_Support", -pitch, "X")
        for i in (1, 2):
            bones[f"Tunnel_Extension_{i}"].location.z = -(length - rest) / 2
        bones["Wheels_Elevation"].location.y = terrain - (length - 3 - 1.3) * sin(
            radians(pitch)
        )
        bpy.context.view_layer.update()
        expected = Vector((0, 1.3, 4)) + Matrix.Rotation(
            radians(pitch), 3, "X"
        ) @ Vector((0, length - 1.3, 0))
        expected = Matrix.Rotation(radians(-yaw), 3, "Z") @ expected
        assert (bones["Pivot"].head - expected).length < 1e-4
        assert abs((bones["Contact"].head - expected).length - 2.05) < 1e-4
        for lod in range(4):
            for obj in bpy.data.collections[f"{lod + 1}0_LOD{lod}"].objects:
                if "_Vestibule" in obj.name or "_Foundation_" in obj.name:
                    assert obj.parent_bone == "Jetway_Root" and all(
                        (obj.matrix_world @ v.co - v.co).length < 1e-4
                        for v in obj.data.vertices
                    )
            for part in ["WheelLeft", "WheelRight"] + (
                ["StairCaster"] if lod < 2 else []
            ):
                bottom = min(v.z for v in coords(part, lod))
                assert abs(bottom - terrain) < 1e-4, (name, lod, part, bottom, terrain)
        results.append([length, yaw, cab, pitch, terrain])
    for b in bones:
        b.matrix_basis = Matrix.Identity(4)
    floor = coords("VestibuleFixed", 0)
    for v in floor[4:6]:
        assert abs(v.z + PIVOT_M[bridge.number] - TERMINAL_M - 5.065) < 1e-4
    for v in floor[6:8]:
        assert abs(v.z - 4) < 1e-4
    for a in bpy.data.actions:
        rig.animation_data.action = a
        part = "Hood" if a.name.startswith("Hood") else "WheelLeft"
        bpy.context.scene.frame_set(0)
        start = coords(part, 0)
        bpy.context.scene.frame_set(25)
        end = coords(part, 0)
        assert max((v - u).length for v, u in zip(start, end, strict=True)) > 0.01, (
            a.name
        )
        rig.animation_data.action = None
        for b in bones:
            b.matrix_basis = Matrix.Identity(4)
    # Evaluate combined extremes and asymmetric motion in cabin coordinates.
    for left, right, top, bends in [
        (0, 0, 50, None),
        (100, 100, 100, None),
        (0, 100, 0, None),
        (100, 0, 50, None),
        # Candidate 03. Clamp the reported -2% horizontal value to frame zero.
        (100, 75, 0, (90, 85)),
    ]:
        for a in bpy.data.actions:
            if not a.name.startswith("Hood"):
                continue
            frame = left if "Left" in a.name else right if "Right" in a.name else top
            if bends and a.name.endswith("_Bend"):
                frame = bends[0 if "Left" in a.name else 1]
            if bends and a.name == "Hood_Top_Vertical":
                frame = 40
            for layer in a.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for curve in bag.fcurves:
                            rig.path_resolve(curve.data_path)[curve.array_index] = (
                                curve.evaluate(frame)
                            )
        bpy.context.view_layer.update()
        for lod in range(3):
            hood = coords("Hood", lod)
            contact = bones["Contact"].head.y
            assert abs(max(v.y for v in coords("CabShell", lod)) - contact) < 1e-4
            roof = coords("Hood_Roof", lod)
            for side, label in ((-1, "Left"), (1, "Right")):
                lower = coords("Hood_" + label + "Lower", lod)
                upper = coords("Hood_" + label + "Upper", lod)
                # Preserve a clear pocket for the open forward door. Check
                # actual evaluated surfaces, including the roof return.
                inner = min(side * v.x for v in lower + upper)
                if side == -1:
                    assert 1.51 < inner < 1.53
                    assert min(v.x for v in roof) < -1.60
                    shell = coords("CabShell", lod)
                    assert min(v.x for v in shell if v.y > contact - 0.01) < -1.69
                else:
                    assert 1.08 < inner < 1.10
                # Check vertical overlap and seating within the fixed throat.
                assert min(p.y for p in upper) < 12.605 + bridge.extra
                assert min(p.y for p in lower) < 12.605 + bridge.extra
                assert min(p.y for p in roof) < 12.605 + bridge.extra
                assert max(p.z for p in lower) > min(p.z for p in upper)
                assert max(p.z for p in upper) > min(p.z for p in roof)
                lip = max(v.y for v in hood if v.z < 4.05 and side * v.x > 1)
                assert 0 <= lip - contact < 0.06
                crown = max(v.y for v in hood if v.z > 5.9 and side * v.x > 1)
                assert 0.75 < crown - contact < 1.16
            assert min(v.y for v in hood) < 12.60 + bridge.extra
    (work / "rig-poses.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8"
    )
    print(name, "PASS", len(results), "poses", len(bpy.data.actions), "actions")


if __name__ == "__main__":
    for bridge in BRIDGES:
        check(Path(sys.argv[-1]).resolve() / bridge.config()["asset"], bridge)
