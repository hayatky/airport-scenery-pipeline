# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional snow remnants in terminal local metres."""

import json
import sys
from math import pi, sin
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
root = Path(sys.argv[-1]).resolve()
cfg = json.loads((HERE / "manifest.json").read_text())


def material(role):
    mat = bpy.data.materials.new(f"M_{asset}_{role}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    connect = mat.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    bs.inputs["Emission Strength"].default_value = 1.6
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


# Left and right limits, centreline, half width, base and maximum depth (m).
areas = {
    "Deck": [
        (-14.6, -6.7, 4.85, 1.55, 8.273, 0.16),
        (-6.2, 2.3, 4.83, 1.26, 8.273, 0.12),
        (-13.3, -10.8, 6.43, 0.56, 8.273, 0.07),
        (-9.9, -7.6, 6.41, 0.59, 8.273, 0.095),
        (-4.2, -0.1, 6.14, 0.71, 8.273, 0.08),
        (-14.8, -12.7, 3.18, 0.55, 8.273, 0.06),
        (-11.6, -7.4, 3.21, 0.58, 8.273, 0.085),
        (-15.3, -10.4, 11.53, 0.28, 8.273, 0.095),
        (-10.2, -5.5, 11.51, 0.29, 8.273, 0.078),
    ],
    "Canopy": [
        (-23.8, -18.2, -19.66, 0.69, 3.901, 0.125),
        (-18, -12, -19.43, 0.53, 3.901, 0.09),
        (-22.5, -13.8, -16.41, 0.76, 3.901, 0.115),
        (-20.1, -18.9, -18.65, 0.35, 3.901, 0.069),
    ],
    "Verge": [
        (-12.49, -9.46, -31.26, 0.157, 0.16, 0.29),
        (-9.32, -5.65, -31.26, 0.158, 0.16, 0.245),
    ],
}
bpy.ops.wm.read_factory_settings(use_empty=True)
dest = root
asset = cfg["asset"]
mat = material("Opaque")
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
for key in ("00_Reference", "90_QA_Helpers"):
    scene.collection.children.link(bpy.data.collections.new(key))
for level in range(4):
    col = bpy.data.collections.new(f"{level + 1}0_LOD{level}")
    scene.collection.children.link(col)
    col.hide_render = col.hide_viewport = level != 0
    for role, banks in areas.items():
        verts, faces, uvs = [], [], []
        for j, (left, right, y, width, base, h) in enumerate(banks):
            if level == 3 and j >= 2:
                continue
            if level == 2 and right - left < 2.6:
                continue
            n = max(2, round((right - left) * [3.5, 1.65, 0.85, 0.32][level]))
            m = [6, 4, 3, 2][level]
            start = len(verts)
            ring = m + 3
            for i in range(n + 1):
                u = i / n
                x = left + (right - left) * u
                f = 0.25 + 0.75 * sin(pi * u) ** 0.24
                phase = x * 2.9 + j * 12
                centre = y + 0.076 * width * sin(phase)
                if role == "Deck" and y < 8:
                    centre += 0.16 * sin(phase * 0.78)
                for k in range(ring):
                    t = 1 if k == m + 1 else -1 if k == m + 2 else -1 + 2 * k / m
                    depth = f * (
                        0.84
                        + 0.095 * sin(phase * 1.7 + t)
                        + 0.064 * sin(phase * 4 - t * 3)
                    )
                    z = (
                        (-0.28 if role == "Verge" else -min(0.038, h * 0.4))
                        if k > m
                        else h
                        * depth
                        * (0.09 + 0.91 * (1 - t * t) ** 0.7)
                        * (0.91 + 0.16 * sin(phase * 2.5 + t * 6))
                    )
                    verts.append((x, centre + width * t * depth, base + z))
                    uvs.append(
                        (
                            0.02 + u * 0.96,
                            0.73 - 0.21 * t if k <= m else 0.51 if k == m + 1 else 0.95,
                        )
                    )
                a = start + i * ring
                if i:
                    for k in range(ring):
                        b = a + k
                        c = a + (k + 1) % ring
                        faces.append((b - ring, b, c, c - ring))
                if i == 0 or i == n:
                    for k in range(1, ring - 1):
                        tri = (a + ring - 1, a + k - 1, a + k)
                        faces.append(tri[::-1] if i else tri)
        label = f"{asset}_{role}_LOD{level}"
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        uv = mesh.uv_layers.new(name="UVMap")
        for face in mesh.polygons:
            face.use_smooth = face.normal.z > 0
            for loop in face.loop_indices:
                uv.data[loop].uv = (
                    uvs[mesh.loops[loop].vertex_index]
                    if len(face.vertices) == 4
                    else ((0.04, 0.05), (0.25, 0.06), (0.2, 0.25))[
                        loop - face.loop_start
                    ]
                )
        mesh.materials.append(mat)
        ob = bpy.data.objects.new(label, mesh)
        col.objects.link(ob)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f"{asset}.blend"), relative_remap=False)
