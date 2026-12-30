# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional snow remnants in terminal local metres."""

import json
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
root = Path(sys.argv[-1]).resolve()
cfg = json.loads((HERE / "manifest.json").read_text())


def material(role):
    mat = bpy.data.materials.new(f"M_{asset}_{role}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    connect = mat.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    bs.inputs["Emission Strength"].default_value = 0.0
    for i, (key, target) in enumerate(
        [
            ("BaseColor", "Base Color"),
            ("Roughness", "Roughness"),
            ("Metallic", "Metallic"),
            ("Normal", "Normal"),
            ("Emissive", "Emission Color"),
        ]
    ):
        tex = nodes.new("ShaderNodeTexImage")
        tex.location = (-885, 490 - i * 325)
        path = dest / "textures" / f"T_{asset}_{role}_{key}.png"
        tex.image = bpy.data.images.load(str(path))
        tex.image.filepath = "//textures/" + path.name
        if key not in ("BaseColor", "Emissive"):
            tex.image.colorspace_settings.name = "Non-Color"
        socket = tex.outputs[0]
        if key == "Normal":
            normal = nodes.new("ShaderNodeNormalMap")
            normal.location = (-440, -400)
            connect(socket, normal.inputs["Color"])
            socket = normal.outputs[0]
        connect(socket, bs.inputs[target])
    return mat


bpy.ops.wm.read_factory_settings(use_empty=True)
dest = root
asset = cfg["asset"]
mat = material("Opaque")
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
height = np.load(root / "height.npy")
for key in ("00_Reference", "90_QA_Helpers"):
    scene.collection.children.link(bpy.data.collections.new(key))


def patch(role, x0, x1, y0, y1, n, m):
    verts = []
    faces = []
    for j in range(m + 1):
        y = y0 + (y1 - y0) * j / m
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            z = height[int((13 - y) * 54), int((19 + x) * 54)]
            if (role == "West" and j == m) or (role == "North" and not j):
                z = 0
            verts.append((x, y, 0.003 + float(z)))
            a = j * (n + 1) + i
            if j and i:
                faces.append((a - n - 2, a - n - 1, a, a - 1))
    border = [
        *range(n),
        *(j * (n + 1) + n for j in range(m)),
        *(m * (n + 1) + i for i in range(n, 0, -1)),
        *(j * (n + 1) for j in range(m, 0, -1)),
    ]
    begin = len(verts)
    verts.extend((verts[i][0], verts[i][1], -0.102) for i in border)
    center = len(verts)
    verts.append(((x0 + x1) / 2, (y0 + y1) / 2, -0.102))
    for k, a in enumerate(border):
        b = (k + 1) % len(border)
        faces.append((a, begin + k, begin + b, border[b]))
        faces.append((center, begin + b, begin + k))
    name = f"{asset}_{role}_LOD{level}"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    for face in mesh.polygons:
        face.use_smooth = face.index < n * m
        for loop in face.loop_indices:
            x, y, z = verts[mesh.loops[loop].vertex_index]
            u, v = (x + 19) * 54 / 2048, 1 - (13 - y) * 54 / 1024
            if abs(face.normal.z) < 1e-4 and z < 0:
                u += face.normal.x * 0.001
                v += face.normal.y * 0.002
            uv.data[loop].uv = (u, v)
    mesh.materials.append(mat)
    ob = bpy.data.objects.new(name, mesh)
    col.objects.link(ob)


for level, (n, m, w, h) in enumerate(
    [(194, 46, 66, 36), (108, 24, 36, 19), (52, 12, 18, 9), (12, 3, 4, 3)]
):
    col = bpy.data.collections.new(f"{level + 1}0_LOD{level}")
    scene.collection.children.link(col)
    col.hide_render = col.hide_viewport = bool(level)
    patch("North", -18.27, 18.27, 3.39, 11.84, n, m)
    patch("West", -18.27, -5.79, -3.56, 3.389, w, h)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f"{asset}.blend"), relative_remap=False)
