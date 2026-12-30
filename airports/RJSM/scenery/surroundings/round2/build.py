# SPDX-License-Identifier: GPL-3.0-or-later
"""SR02. Standalone southwest lean-to, +Y towards the tall roof."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

dest = Path(sys.argv[-1]).resolve()
asset = json.loads(Path(__file__).with_name("manifest.json").read_text())["asset"]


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


def panel(group, tile, x, y, z, w, d, h, pitch=0, wedge=False, strips=1):
    """Slope runs towards +Y. For a wall only the upper ring follows it."""
    if lod == 3:
        group = "Envelope"
    elif lod == 2:
        group = (
            "Roof" if group in ("Seam", "Sheet", "Flashing", "Fascia") else "Exterior"
        )
    verts, faces, swatches = parts[group]
    start = len(verts)
    # Each successive section shares its ring with the preceding section.
    for i in range(strips + 1):
        for b, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            rise = 0 if wedge and c < 0 else pitch * b * d / 2
            verts.append(
                Vector(
                    (x + w * (i / strips - 0.5), y + b * d / 2, z + c * h / 2 + rise)
                )
            )
    faces.append(tuple(start + j for j in (1, 0, 3, 2)))
    swatches.append(12 if tile < 4 else tile)
    for i in range(strips):
        for side, seq in enumerate(
            ((1, 5, 4, 0), (3, 7, 6, 2), (0, 4, 7, 3), (5, 1, 2, 6))
        ):
            faces.append(tuple(start + i * 4 + j for j in seq))
            if tile < 4:
                swatches.append(i % 4 if side == 1 else 12)
            else:
                swatches.append(tile)
    faces.append(tuple(start + strips * 4 + j for j in (0, 1, 2, 3)))
    swatches.append(12 if tile < 4 else tile)


def assemble():
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    col.hide_render = col.hide_viewport = bool(lod)
    for group, (verts, faces, tiles) in parts.items():
        label = f"{asset}_{group}_LOD{lod}"
        mesh = bpy.data.meshes.new(label)
        center = sum(verts, Vector()) / len(verts)
        mesh.from_pydata([v - center for v in verts], [], faces)
        mesh.update()
        for edge in mesh.edges:
            edge.use_seam = True
        uv = mesh.uv_layers.new(name="UVMap")
        for face, tile in zip(mesh.polygons, tiles, strict=True):
            # Crop narrow trims rather than stretching the full swatch.
            a, b, c = (verts[k] for k in face.vertices[:3])
            w, h = (b - a).length, (c - b).length
            du, dv = min(1, w / 4.25), min(1, h / 5.7)
            for loop, (u, v) in zip(
                face.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1)), strict=True
            ):
                uv.data[loop].uv = (
                    (tile % 4 + 0.5 + (u - 0.5) * du * 480 / 512) / 4,
                    1 - (tile // 4 + 0.5 - (v - 0.5) * dv * 480 / 512) / 4,
                )
        mesh.materials.append(mat)
        ob = bpy.data.objects.new(label, mesh)
        ob.location = center
        col.objects.link(ob)


def exterior():
    # Stable silhouette across all four levels. Ground skirt is independent.
    slope = 0.092
    panel("Footing", 8, 0, 0.15, -0.22, 25.23, 5.29, 1.36)
    panel("Wall", 4, 0, 0.15, 2.91, 25.12, 5.18, 5.02, slope, True, 6)
    panel("Sheet", 0, 0, 0, 5.47, 25.80, 5.70, 0.17, slope, strips=6)
    for i in range(6):
        width = 4.30
        x = (i - 2.5) * width
        if lod < 2:
            panel("Siding", 4 + (i * 3) % 4, x * 0.97, -2.455, 2.77, 4.15, 0.064, 4.77)
            for j in range((8 if not lod else 2) - int(i == 5)):
                panel(
                    "Seam",
                    11,
                    x - 2.15 + (j + 1) * width / (8 if not lod else 2),
                    0,
                    5.572,
                    0.036,
                    5.68,
                    0.062,
                    slope,
                )
    panel("Fascia", 10, 0, -2.82, 5.105, 25.83, 0.105, 0.34)
    panel("Flashing", 11, 0, 2.786, 5.825, 25.84, 0.134, 0.23)
    panel("Shadow", 12, 0, -2.498, 4.74, 25.12, 0.11, 0.47)
    for sign in (-1, 1):
        panel("Verge", 10, sign * 12.86, 0, 5.37, 0.127, 5.72, 0.36, slope)
        panel("Corner", 10, sign * 12.54, -2.45, 2.73, 0.18, 0.23, 4.87)
    # Opaque recesses. Their proportions are illustrative, not measured.
    for j in range(6):
        x = 4.16 * (j - 2.5)
        panel("Inset", 9, x, -2.506, 3.615, 3.65, 0.082, 1.01)
        if lod < 3:
            panel("Sill", 11, x, -2.573, 3.072, 3.81, 0.26, 0.106)
            panel("Hood", 10, x, -2.59, 4.184, 3.86, 0.32, 0.15, 0.12)
            for side in (-1, 1):
                panel("Jamb", 13, x + side * 1.83, -2.572, 3.63, 0.104, 0.119, 1.085)
            if lod < 2:
                for k in (-1, 0, 1):
                    panel(
                        "Mullion", 10, x + k * 0.91, -2.571, 3.616, 0.052, 0.086, 1.012
                    )
                if not lod:
                    panel("Transom", 13, x, -2.569, 3.852, 3.58, 0.071, 0.049)
                    for k in range(4):
                        panel(
                            "Brackets",
                            14,
                            x + (k - 1.5) * 1.06,
                            -2.55,
                            2.936,
                            0.085,
                            0.19,
                            0.20,
                        )
    if lod < 3:
        panel("Gutter", 11, 0, -2.922, 5.013, 25.91, 0.144, 0.168)
        panel("Coping", 14, 0, -2.507, 0.46, 25.24, 0.119, 0.079)
        for j in range(7):
            x = (j - 3) * 4.16
            panel("Posts", 10, x, -2.551, 2.61, 0.142, 0.17, 4.79)
            if lod < 2:
                panel("Shoe", 8, x, -2.53, 0.076, 0.285, 0.325, 1.18)
                panel("Outrigger", 12, x, -2.658, 4.91, 0.125, 0.44, 0.144, slope)
                if j in (0, 3, 6):
                    panel("Downpipe", 11, x, -2.72, 2.372, 0.127, 0.136, 5.15)
                    panel("Hopper", 10, x, -2.80, 4.853, 0.235, 0.368, 0.21)
                    if not lod:
                        for z in (0.68, 2.52, 4.53):
                            panel("Clips", 14, x, -2.69, z, 0.154, 0.22, 0.06)
        if not lod:
            for i in range(49):
                x = (i - 24) * 0.517
                panel("Ribs", 5, x, -2.495, 1.741, 0.038, 0.052, 2.45)
                panel("GutterClip", 10, x, -2.927, 5.022, 0.044, 0.163, 0.203)
            for sign in (-1, 1):
                for i in range(10):
                    y = -2.16 + i * 0.51
                    panel(
                        "EndRibs",
                        6,
                        sign * 12.575,
                        y,
                        2.86 + y * slope / 2,
                        0.053,
                        0.046,
                        4.84 + y * slope,
                    )


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
for name in (
    "00_Reference",
    "10_LOD0",
    "20_LOD1",
    "30_LOD2",
    "40_LOD3",
    "90_QA_Helpers",
):
    scene.collection.children.link(bpy.data.collections.new(name))
mat = material("Opaque")
for level in range(4):
    lod = level
    parts = defaultdict(lambda: ([], [], []))
    exterior()
    assemble()
bpy.ops.wm.save_as_mainfile(filepath=str(dest / f"{asset}.blend"), relative_remap=False)
