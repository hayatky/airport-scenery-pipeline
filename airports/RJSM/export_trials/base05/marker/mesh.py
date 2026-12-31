# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate one flat non-emissive calibration tile per group in Blender 4.5."""

import json
import sys
from pathlib import Path

import bpy

root = Path(sys.argv[-1]).resolve()
for name in json.loads((root / "plan.json").read_bytes())["models"]:
    folder = root / name
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.render.filepath = "//renders/"
    for key in [
        "00_Reference",
        "10_LOD0",
        "20_LOD1",
        "30_LOD2",
        "40_LOD3",
        "90_QA_Helpers",
    ]:
        scene.collection.children.link(bpy.data.collections.new(key))
    mat = bpy.data.materials.new("M_" + name + "_Opaque")
    mat.use_nodes = True
    tree = mat.node_tree
    bs = tree.nodes.get("Principled BSDF")
    for i, (suffix, slot) in enumerate(
        [
            ("BaseColor", "Base Color"),
            ("Metallic", "Metallic"),
            ("Roughness", "Roughness"),
            ("Normal", "Normal"),
            ("Emissive", "Emission Color"),
        ]
    ):
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.location = (-810, 540 - i * 320)
        file = f"T_{name}_Opaque_{suffix}.png"
        tex.image = bpy.data.images.load(str(folder / "textures" / file))
        tex.image.filepath_raw = "//textures/" + file
        if i in (1, 2, 3):
            tex.image.colorspace_settings.name = "Non-Color"
        out = tex.outputs[0]
        if i == 3:
            nm = tree.nodes.new("ShaderNodeNormalMap")
            tree.links.new(out, nm.inputs["Color"])
            out = nm.outputs[0]
        tree.links.new(out, bs.inputs[slot])
    for i in range(4):
        col = bpy.data.collections[f"{i + 1}0_LOD{i}"]
        label = f"{name}_Plate_LOD{i}"
        m = bpy.data.meshes.new(label)
        vs = [
            (x, y, z)
            for z in (-0.34, 0.34)
            for x, y in [(-1.2, -1.2), (1.2, -1.2), (1.2, 1.2), (-1.2, 1.2)]
        ]
        faces = [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            *((k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)),
        ]
        m.from_pydata(vs, [], faces)
        m.materials.append(mat)
        layer = m.uv_layers.new(name="UVMap")
        for face in m.polygons:
            low, high = (0.02, 0.98) if face.index == 1 else (0.02, 0.08)
            for j, uv in zip(
                face.loop_indices,
                [(low, low), (high, low), (high, high), (low, high)],
                strict=True,
            ):
                layer.data[j].uv = uv
        obj = bpy.data.objects.new(label, m)
        obj.location.z = -0.28
        col.objects.link(obj)
        col.hide_viewport = col.hide_render = i != 0
    target = folder / (name + ".blend")
    assert not target.exists()
    bpy.ops.wm.save_as_mainfile(filepath=str(target), relative_remap=False)
