# SPDX-License-Identifier: GPL-3.0-or-later
"""Exterior model for isolated MSFS testing."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(sys.argv[-1]).resolve()
cfg = json.loads((root / "manifest.json").read_text())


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
        tex.image = bpy.data.images.new(path.name, 1, 1)
        tex.image.source = "FILE"
        tex.image.filepath_raw = "//textures/" + path.name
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


def box(group, tile, x, y, z, w, d, h, slope=0, top_only=False):
    if lod == 3:
        group = "Envelope"
    if lod == 2:
        group = (
            "Upper"
            if group in {"Roof", "Ridge", "Eave", "Rake", "Gables", "UpperWall"}
            else "Walls"
        )
    vs, faces, cells = parts[(group, tile == -1)]
    start = len(vs)
    for c in (-1, 1):
        for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            rise = 0 if top_only and c < 0 else slope * b * d / 2
            vs.append(Vector((x + a * w / 2, y + b * d / 2, z + c * h / 2 + rise)))
    for seq in [
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]:
        faces.append([start + j for j in seq])
        cells.append(tile)


def finish():
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    col.hide_render = col.hide_viewport = lod != 0
    for (group, glass), (vs, faces, cells) in parts.items():
        label = f"{asset}_{group}_LOD{lod}"
        mesh = bpy.data.meshes.new(label)
        centre = sum(vs, Vector()) / len(vs)
        mesh.from_pydata([v - centre for v in vs], [], faces)
        mesh.update()
        uv = mesh.uv_layers.new(name="UVMap")
        for face, tile in zip(mesh.polygons, cells, strict=True):
            if face.normal.z < -0.99:
                order = [(0, 1), (1, 1), (1, 0), (0, 0)]
            else:
                order = [(0, 0), (1, 0), (1, 1), (0, 1)]
            if tile == 13 and face.normal.z > 0.99:
                order = [
                    (0.5 + vs[k].x / 10.1, 0.5 + vs[k].y / 10.1) for k in face.vertices
                ]
            for loop, (u, v) in zip(face.loop_indices, order, strict=True):
                if glass:
                    value = (u, v)
                else:
                    value = (
                        (tile % 4 + 0.02 + 0.96 * u) / 4,
                        1 - (tile // 4 + 0.02 + 0.96 * (1 - v)) / 4,
                    )
                uv.data[loop].uv = value
        mesh.materials.append(mats[int(glass)])
        ob = bpy.data.objects.new(label, mesh)
        ob.location = centre
        col.objects.link(ob)


def ring(group, tile, z, h, r, R):
    from math import cos, pi, sin

    vs, faces, cells = parts[("Crown" if lod >= 2 else group, False)]
    start = len(vs)
    for level, rad in [(z, r), (z + h, R)]:
        for i in range(8):
            a = (i + 0.5) * pi / 4
            vs.append(Vector((rad * cos(a), rad * sin(a), level)))
    for i in range(8):
        j = (i + 1) % 8
        faces.append([start + k for k in (i, j, j + 8, i + 8)])
        cells.append(tile)
    for i in (1, 3, 5):
        q = [0, i, i + 1, i + 2]
        faces.extend([[start + k for k in reversed(q)], [start + 8 + k for k in q]])
        cells.extend([tile, tile])


def facade():
    box("Shaft", 8, 0, 0, 10.6, 6.4, 6.4, 23)
    box("Collar", 9, 0, 0, 22.09, 6.6, 6.6, 0.36)
    ring("Cowl", 6, 21.98, 1.77, 3.87, 5.32)
    ring("Track", 3, 23.7, 0.86, 5.35, 5.35)
    ring("Glazing", 7, 24.52, 2.96, 4.49, 5.19)
    ring("WingCap", 9, 27.44, 0.52, 5.47, 5.47)
    if lod < 3:
        ring("Eave", 2, 24.48, 0.18, 5.51, 5.51)
        ring("Roof", 13, 27.91, 0.26, 5.18, 4.75)
    box("Foot", 9, 0, 0, 0.17, 6.61, 6.61, 1.55)
    if lod < 2:
        from math import cos, pi, sin

        for i in range(8):
            a = (i + 0.5) * pi / 4
            vs = parts[("Frame", False)][0]
            box("Frame", 6, 0, 0, 26, 0.17, 0.17, 2.93)
            for v in vs[-8:]:
                rad = 4.5 + (v.z - 24.56) * 0.68 / 2.88
                v.x += rad * cos(a)
                v.y += rad * sin(a)
        for s in (-1, 1):
            for t in (-1, 1):
                box("Edge", 15, s * 3.14, t * 3.14, 11.36, 0.22, 0.22, 21.19)
        if lod == 0:
            # Two panes per face and a shallow reveal below the roof.
            for j in range(8):
                a = j * pi / 4
                vs = parts[("Mullion", False)][0]
                box("Mullion", 3, 0, 0, 26, 0.107, 0.107, 2.88)
                for v in vs[-8:]:
                    rad = (4.49 + (v.z - 24.52) * 0.70 / 2.96) * cos(pi / 8)
                    v.x += rad * cos(a)
                    v.y += rad * sin(a)
            for s in (-1, 1):
                box("Sill", 3, 0, s * 3.21, 1.005, 6.46, 0.165, 0.16)
                box("SillSide", 3, s * 3.21, 0, 1.014, 0.165, 6.39, 0.17)
                for t in (-1, 1):
                    box("Recess", 14, 1.58 * t, 3.193 * s, 11.57, 0.056, 0.045, 20.97)
                    box("Reveal", 14, 3.193 * s, 1.58 * t, 11.57, 0.045, 0.056, 20.97)
            for i in range(6):
                for s in (-1, 1):
                    box("Joint", 14, 0, s * 3.2, 2.9 + 3.16 * i, 6.1, 0.034, 0.045)
                    box("Joint", 14, s * 3.2, 0, 2.9 + 3.16 * i, 0.034, 6.1, 0.045)
            ring("Lip", 3, 27.35, 0.105, 5.22, 5.22)


bpy.ops.wm.read_factory_settings(use_empty=True)
dest = root
asset = cfg["asset"]
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
for key in (
    "00_Reference",
    "10_LOD0",
    "20_LOD1",
    "30_LOD2",
    "40_LOD3",
    "90_QA_Helpers",
):
    scene.collection.children.link(bpy.data.collections.new(key))
mats = [material("Opaque")]
for level in range(4):
    lod = level
    parts = defaultdict(lambda: ([], [], []))
    facade()
    finish()
scene.render.filepath = "//renders/"
for screen in bpy.data.screens:
    for area in screen.areas:
        for sp in area.spaces:
            if sp.type == "FILE_BROWSER" and sp.params:
                sp.params.directory = b"_" * 1022
                sp.params.directory = b"//"
bpy.ops.wm.save_as_mainfile(filepath=str(dest / f"{asset}.blend"), relative_remap=False)
