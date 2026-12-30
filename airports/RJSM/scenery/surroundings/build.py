# SPDX-License-Identifier: GPL-3.0-or-later
"""Four silhouettes of a single distant roof and attached low wing."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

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
            if face.index % 6 == 0:
                order = [(0, 1), (1, 1), (1, 0), (0, 0)]
            else:
                order = [(0, 0), (1, 0), (1, 1), (0, 1)]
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


def facade():
    # The long sides face +/-Y. Keep the public-facing end cap and lower wing.
    box("Shell", 0, 0, 0, 5.76, 88.8, 24.8, 13.32)
    box("Wing", 8, -46.65, 0.2, 2.04, 4.72, 23, 5.82)
    box("WingCap", 12, -46.74, 0.2, 5.035, 5.04, 23.5, 0.23, 0.018)
    box("Ridge", 10, 0, 0, 13.377, 90, 0.68, 0.194)
    for side in (-1, 1):
        box("Roof", 1, 0, side * 6.54, 12.921, 90, 13.08, 0.255, -side * 0.056)
        box("UpperWall", 0, 0, side * 12.394, 11.83, 88.91, 0.14, 1.32)
        box("Eave", 2, 0, side * 13.016, 12.42, 90, 0.23, 0.513)
        box("Shadow", 7, 0, side * 12.492, 5.15, 87.6, 0.102, 10.63)
        box("Track", 3, 0, side * 12.91, 10.78, 89.3, 1.02, 0.68)
        for bay in (-1, 0, 1):
            count = [8, 4, 2, 1][lod]
            for j in range(count):
                step = 28.47 / count
                x = bay * 29.42 + (j - (count - 1) / 2) * step
                box(
                    "Leaves",
                    (4, 5, 15)[(bay + j + 1) % 3],
                    x,
                    side * (12.609 + (j % 2) * 0.041),
                    5.08,
                    step - 0.043,
                    0.119,
                    10.54,
                )
                if lod < 2:
                    box(
                        "Seals",
                        3,
                        x - step / 2 + 0.047,
                        side * 12.736,
                        5.15,
                        0.097,
                        0.076,
                        10.46,
                    )
                    box("Toe", 7, x, side * 12.755, 0.32, step - 0.05, 0.056, 0.32)
                if not lod:
                    for h in (2.1, 4.16, 6.22, 8.28):
                        box(
                            "CrossRails",
                            6,
                            x,
                            side * 12.751,
                            h,
                            step - 0.104,
                            0.065,
                            0.065,
                        )
        if lod < 3:
            for x in (-44.12, -14.71, 14.71, 44.12):
                box("Pier", 6, x, side * 12.874, 5.28, 0.71, 1.021, 12.11)
                box("Head", 2, x, side * 13.214, 11.47, 0.84, 0.55, 1.43)
                if lod < 2:
                    box(
                        "Drain", 2, x - 0.194, side * 13.411, 5.622, 0.127, 0.135, 11.61
                    )
                    box("Socket", 9, x, side * 12.887, 0.097, 0.876, 1.163, 1.29)
            box("Band", 2, 0, side * 13.428, 10.55, 89.4, 0.075, 0.143)
    for end in (-1, 1):
        for side in (-1, 1):
            box(
                "Gables",
                0,
                end * 44.318,
                side * 6.20,
                11.94,
                0.303,
                12.40,
                1.84,
                -side * 0.056,
                True,
            )
    if lod < 3:
        for end in (-1, 1):
            for j in range(2):
                side = 1 - 2 * j
                box(
                    "Rake",
                    3,
                    end * 44.869,
                    side * 6.55,
                    12.43,
                    0.32,
                    13.21,
                    0.61,
                    -side * 0.056,
                )
            box("EndBand", 2, end * 44.55, 0, 10.71, 0.41, 24.84, 0.21)
            if lod < 2:
                for j in range(13):
                    box(
                        "EndBattens",
                        6,
                        end * 44.47,
                        (j - 6) * 2.04,
                        5.19,
                        0.133,
                        0.097,
                        11.29,
                    )
        box("WingStripe", 3, -49.086, 0.2, 4.64, 0.178, 23.12, 0.24)
        box("WingDoor", 9, -49.061, -6.7, 1.982, 0.133, 4.9, 4.332)
        if lod < 2:
            for j in range(5):
                box("UpperLights", 11, -49.055, 1.4 + j * 1.81, 3.306, 0.12, 1.64, 0.82)
                box("Sills", 2, -49.16, 1.4 + j * 1.81, 2.834, 0.28, 1.72, 0.117)
        if not lod:
            for j in range(78):
                for side in (-1, 1):
                    box(
                        "RoofSeams",
                        10,
                        (j - 38.5) * 1.144,
                        side * 6.55,
                        13.068,
                        0.045,
                        12.98,
                        0.076,
                        -side * 0.056,
                    )
            for j in range(6):
                box("WingPosts", 8, -49.14, -11 + j * 4.44, 2.21, 0.21, 0.25, 5.54)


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
bpy.ops.wm.save_as_mainfile(filepath=str(dest / f"{asset}.blend"), relative_remap=False)
