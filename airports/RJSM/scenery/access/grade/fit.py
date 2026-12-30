# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit only threshold components on independent copies, without adjusting terrain."""

import json
import runpy
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ground"))
import bpy
from mathutils import Vector
from rjsm_inputs import WORK

here = Path(__file__).resolve().parent
home = here.parents[2]
sys.path.insert(0, str(home.parents[1]))
from tools.inspect_asset import inspect  # noqa: E402

out = Path(sys.argv[-1]).resolve()
ref = WORK / "annexes/c"
spec = json.loads((home / "scenery/annexes/dimensions.json").read_text())
heights = json.loads((home / "scenery/annexes/elevations.json").read_text())
comparison = json.loads((out / "comparison.json").read_text())
names = ["WestGarage", "WestUtility"]


def gate_z(x, doors):
    left, _, right = min(
        [doors[i : i + 3] for i in range(0, len(doors), 3)],
        key=lambda d: abs(d[1][0] - x),
    )
    t = max(0, min(1, (x - left[0]) / (right[0] - left[0])))
    return left[2] * (1 - t) + right[2] * t


def fit(name):
    target = out / name
    target.mkdir()
    shutil.copytree(ref / name / "textures", target / "textures")
    filename = f"RJSM_{name}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(ref / name / filename))
    doors = comparison[name]["doors"]
    x0 = spec[name][0]
    log = {}
    for obj in bpy.data.objects:
        role = obj.name.split("_")[-2]
        if role not in (
            "DockReveals",
            "RollerDoors",
            "Tracks",
            "Buffers",
            "Reflectors",
            "Downpipe",
            "Pilaster",
        ):
            continue
        changes = 0
        for v in obj.data.vertices:
            # Hidden LOD collections do not necessarily have evaluated world matrices.
            assert (
                not obj.parent
                and obj.scale == Vector((1, 1, 1))
                and not any(obj.rotation_euler)
            )
            x, y, z = obj.location + v.co
            if role in ("Downpipe", "Pilaster"):
                key = ("N" if y > 0 else "S") + ("E" if x > 0 else "W")
                delta = comparison[name][key][0]
            else:
                assert y > 0
                delta = gate_z(x0 + x, doors)
            if role in ("Buffers", "Reflectors"):
                v.co.z += delta - 0.055
            elif z < 0.01:
                v.co.z += delta - 0.06
            else:
                continue
            changes += 1
        log[obj.name] = changes
        obj.data.update()
    assert sum("RollerDoors" in n and count > 0 for n, count in log.items()) == 3
    for i in range(3):
        assert log[f"RJSM_{name}_RollerDoors_LOD{i}"] == 4 * len(doors) // 3
    bpy.ops.wm.save_as_mainfile(filepath=str(target / filename), relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(target / filename))
    for i in range(3):
        ob = bpy.data.objects[f"RJSM_{name}_RollerDoors_LOD{i}"]
        for j in range(0, len(doors), 3):
            low = [
                (ob.location + ob.data.vertices[8 * (j // 3) + k].co).z for k in (3, 2)
            ]
            for t, q in enumerate((low[0], sum(low) / 2, low[1])):
                assert -0.121 < q - doors[j + t][2] < 0, (name, i, j, q)
    reports = {}
    for i in range(4):
        key = f"{i + 1}0_LOD{i}"
        reports[key] = inspect(
            [key], [], "building" if not i else f"building_lod{i}", True
        )
    assert all(r["passed"] for r in reports.values())
    (target / "qa.json").write_text(
        json.dumps(dict(lods=reports, passed=True, changed=log), indent=2)
    )
    runpy.run_path(str(home / "export_probe.py"))
    for i in range(4):
        model = json.loads((target / "probe" / f"RJSM_{name}_LOD{i}.gltf").read_text())
        assert all(
            {"NORMAL", "TANGENT", "TEXCOORD_0"} <= p["attributes"].keys()
            for m in model["meshes"]
            for p in m["primitives"]
        )


for name in names:
    fit(name)


def render(variant, model):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 4
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 620
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Diffuse")
    scene.world.color = (0.64, 0.72, 0.85)
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.data.energy = 2.1
    sun.data.angle = 0.2
    sun.rotation_euler = Vector((0.46, -0.85, -1)).to_track_quat("-Z", "Y").to_euler()
    for mat, tris in json.loads((out / (variant + ".json")).read_text()).items():
        mesh = bpy.data.meshes.new(mat)
        mesh.from_pydata(
            [v for tri in tris for v in tri],
            [],
            [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))],
        )
        layer = mesh.uv_layers.new()
        for loop in mesh.loops:
            x, y, _z = mesh.vertices[loop.vertex_index].co
            layer.data[loop.index].uv = (x / 8, y / 8)
        with bpy.data.libraries.load(
            str(WORK / "ground/f/projection.blend"), link=True
        ) as (_, lib):
            lib.materials = ["RJSM_" + mat]
        mesh.materials.append(lib.materials[0])
        scene.collection.objects.link(bpy.data.objects.new(mat, mesh))
    for name in names:
        with bpy.data.libraries.load(
            str(model / name / f"RJSM_{name}.blend"), link=True
        ) as (_, lib):
            lib.collections = ["10_LOD0"]
        it = bpy.data.objects.new(name, None)
        it.instance_type = "COLLECTION"
        it.instance_collection = lib.collections[0]
        it.location = (*spec[name][:2], heights[name][0] - 28.5)
        scene.collection.objects.link(it)
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    for label, eye, aim, lens in [
        ("garage", (-167, 42.5, 2.15), (-167, 22.3, 2.0), 20),
        ("utility", (-191.5, 44.5, 2.32), (-191.5, 31.25, 2.24), 26),
        ("detail", (-184.4, 36.7, 1.38), (-188.15, 31.35, 1.26), 33),
        ("rear", (-188, -15, 3.2), (-185, 7, 2.85), 27),
    ]:
        cam.location = eye
        cam.rotation_euler = (
            (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        )
        cam.data.lens = lens
        scene.render.filepath = str(
            out / f"{variant}-{'C' if model == ref else 'fit'}-{label}.png"
        )
        bpy.ops.render.render(write_still=True)


for mode, models in [("raw", ref), ("dense", ref), ("dense", out)]:
    render(mode, models)
