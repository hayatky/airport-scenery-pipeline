# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared four-LOD builder for East C, Gable D and the tower study."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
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


def box(group, tile, x, y, z, w, d, h, slope=0, top_only=False):
    if asset.endswith("MainGable"):
        # Only the positive X end faces the two obstructed poles.
        if group in {"Shell", "Returns"} and x + w / 2 > 48:
            x -= 1
            w -= 2
        elif group in {"Foot", "Pilaster", "Gable"} and x > 0:
            x -= 2
        elif group == "Rake" and x > 0:
            x -= 2.75
        elif group in {"WingCap", "Eave"} or (group == "Roof" and x + w / 2 > 49):
            x -= 1.375
            w -= 2.75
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
        cells.append(
            3
            if asset.endswith("MainEast")
            and lod == 3
            and tile == 4
            and seq == (2, 3, 7, 6)
            else tile
        )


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
            if face.index % 6 == 0:
                order = [(0, 1), (1, 1), (1, 0), (0, 0)]
            else:
                order = [(0, 0), (1, 0), (1, 1), (0, 1)]
            for loop, (u, v) in zip(face.loop_indices, order, strict=True):
                if (
                    asset.endswith("MainGable")
                    and tile in (1, 12)
                    and face.index % 6 in (0, 1)
                ):
                    u = (vs[mesh.loops[loop].vertex_index].x + 50) / 100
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


def east():
    for side in (-1, 1):
        x = side * 29
        box("Core", 8, x, 0, 3.42, 43, 27, 8.04)
        box("Roof", 1, x, 0, 7.58, 43.3, 27.65, 0.33)
        box("Wing", 0, side * 56.7, 3, 2.67, 12.4, 20.5, 6.54)
        box("WingCap", 10, side * 56.7, 3, 6.1, 12.75, 20.94, 0.34)
        for i in range(3):
            u = side * (14.5 + 14 * i)
            box("Bays", 4, u, 16, 2.39, 8, 5.55, 5.98)
            box("Caps", 10, u, 16, 5.53, 8.37, 6, 0.32)
            if lod < 3:
                box("Panel", 3, u, 18.8, 2.14, 6.65, 0.2, 4.76)
                box("Track", 6, u, 18.94, 4.67, 7.32, 0.19, 0.32)
                if lod < 2:
                    for s in (-1, 1):
                        box("Frame", 8, u + s * 3.36, 18.98, 2.15, 0.22, 0.23, 4.8)
                    box("Skirt", 6, u, 18.95, 0.21, 6.6, 0.13, 0.73)
                    if not lod:
                        for j in range(7):
                            box("Rib", 9, u, 18.91, 0.76 + j * 0.51, 6.47, 0.06, 0.055)
                        for s in (-1, 1):
                            box("Drain", 6, u + s * 3.86, 18.84, 2.63, 0.14, 0.2, 5.75)
        if lod < 3:
            for s in (-1, 1):
                box("Eave", 6, x, s * 13.83, 7.48, 43.34, 0.16, 0.39)
                if lod < 2:
                    box("Plinth", 9, x, s * 13.5, 0.19, 42.98, 0.17, 0.98)
                    for j in range(7):
                        box(
                            "Upright",
                            15,
                            x + (j - 3) * 6.85,
                            s * 13.58,
                            3.89,
                            0.27,
                            0.22,
                            6.37,
                        )
    box("Link", 8, 0, 1, 3.62, 15, 32, 8.44)
    box("LinkCap", 10, 0, 1, 8, 15.36, 32.35, 0.36)
    if lod < 2:
        for i in (-1, 0, 1):
            box("Trim", 6, i * 4, 17, 4, 0.24, 0.19, 7.48)


def gable():
    box("Shell", 0, 0, 0, 5.96, 98, 51, 13.72)
    box("WingCap", 10, 0, 0, 16.79, 100, 0.66, 0.23)
    box("Track", 3, 0, 25.86, 11.32, 94, 1.32, 0.66)
    for s in [-1, 1]:
        box("Eave", 2, 0, s * 26.34, 12.72, 100, 0.34, 0.52)
        # Slopes along Y, descending from the ridge.
        n = (20, 10, 4, 1)[lod]
        for j in range(n):
            w = 100 / n
            x = (j + 0.5) * w - 50
            box(
                "Roof", 1 if s > 0 else 12, x, s * 13.2, 14.84, w, 26.4, 0.26, -s * 0.14
            )
        for end in [-1, 1]:
            box(
                "Gable",
                0,
                end * 48.87,
                s * 12.75,
                13.77,
                0.32,
                25.5,
                2.02,
                -s * 0.14,
                True,
            )
            if lod < 3:
                box(
                    "Rake",
                    2,
                    end * 49.91,
                    s * 13.2,
                    14.64,
                    0.25,
                    26.36,
                    0.41,
                    -s * 0.14,
                )
        if lod < 3:
            box("Foot", 9, s * 49.04, 0, 0.13, 0.18, 51.12, 1.86)
            for k in range(10):
                y = (k - 4.5) * 5
                if lod < 2:
                    box("Pilaster", 8, s * 49.06, y, 6.15, 0.27, 0.38, 13.88)
            box("Returns", 8, s * 46.85, 25.7, 5.12, 4.33, 0.52, 11.97)
    if lod < 3:
        for j in range(6):
            x = (j - 2.5) * 16
            box("RidgeBase", 3, x, 0, 16.92, 2.91, 2.1, 0.54)
            box("Hood", 8, x, 0, 17.36, 3.34, 2.4, 0.44)
            if lod == 0:
                for side in [-1, 1]:
                    box("Slot", 7, x, side * 1.09, 17.02, 2.53, 0.12, 0.17)
        for x in [-42, -21, 0, 21, 42]:
            box("Downpipe", 6, x, -25.67, 6.12, 0.22, 0.4, 13.46)
    count = (20, 10, 5, 2)[lod]
    for i in range(count):
        step = 89.4 / count
        x = (i + 0.5) * step - 44.7
        y = 25.69 + (i % 2) * 0.11
        box("Leaf", 4 + i % 2, x, y, 5.23, step - 0.035, 0.2, 11.7)
        if lod < 2:
            box("Reveal", 6, x - step / 2 + 0.044, y + 0.134, 5.57, 0.11, 0.108, 10.95)
            box("Base", 6, x, y + 0.13, 0.17, step - 0.04, 0.1, 1.04)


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


def tower():
    box("Shaft", 8, 0, 0, 10.6, 6.4, 6.4, 23)
    ring("Cowl", 6, 22, 1.7, 3.7, 5.32)
    ring("Track", 3, 23.7, 0.86, 5.32, 5.32)
    ring("Glazing", 7, 24.56, 2.88, 4.5, 5.18)
    ring("WingCap", 9, 27.44, 0.52, 5.47, 5.47)
    if lod < 3:
        ring("Eave", 2, 24.48, 0.18, 5.51, 5.51)
        ring("Roof", 13, 27.96, 0.21, 5.18, 4.75)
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
            for i in range(6):
                for s in (-1, 1):
                    box("Joint", 14, 0, s * 3.2, 2.9 + 3.16 * i, 6.1, 0.034, 0.045)
                    box("Joint", 14, s * 3.2, 0, 2.9 + 3.16 * i, 0.034, 6.1, 0.045)
            ring("Lip", 3, 27.35, 0.13, 5.22, 5.22)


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
facade = {
    "RJSM_B05MainEast": east,
    "RJSM_B05MainGable": gable,
    "RJSM_B05MainTower": tower,
}[asset]
for level in range(4):
    lod = level
    parts = defaultdict(lambda: ([], [], []))
    facade()
    finish()
bpy.ops.wm.save_as_mainfile(filepath=str(dest / f"{asset}.blend"), relative_remap=False)
