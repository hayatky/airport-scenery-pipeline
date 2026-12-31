# SPDX-License-Identifier: GPL-3.0-or-later
"""Segmented barrel roof with a stepped surround."""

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
    if asset.endswith("MainBow"):
        if group in {"StairCrown", "CrownEdge", "Lights", "Brackets"}:
            return
        x *= 58 / 72
        w *= 58 / 72
        y *= 56 / 58
        d *= 56 / 58
        slope *= 72 / 58
    side_wall = lod == 3 and group == "Wing" and "--windows" in sys.argv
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
            rise = 0 if top_only and c < 0 else slope * a * w / 2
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
        cells.append(12 if side_wall and seq in [(1, 2, 6, 5), (3, 0, 4, 7)] else tile)


def flush_pocket(side):
    """Carry the apron-facing wall through the plinth joint with no upward ledge."""
    group = "Walls" if lod == 2 else "Pocket"
    vs, faces, cells = parts[(group, False)]
    start = len(vs)
    for z, front in [(-0.9, 29.08), (1.07, 29.08), (9.16, 29.0)]:
        for dx, y in [(-4.5, 25.62), (4.5, 25.62), (4.5, front), (-4.5, front)]:
            vs.append(Vector((side * 25.5 + dx, y, z)))
    for seq in [(3, 2, 1, 0), (8, 9, 10, 11)]:
        faces.append([start + i for i in seq])
        cells.append(6)
    for base in [start, start + 4]:
        for i in range(4):
            a, b = base + i, base + (i + 1) % 4
            faces.append([a, b, b + 4, a + 4])
            cells.append(9 if i == 2 and base == start else 6)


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
            if face.normal.z < -0.5:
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


def vault():
    # A continuous curved silhouette, short projecting rectangular fascia.
    n = (24, 16, 10, 6)[lod]
    w = 24 / n
    for i in range(n):
        x = (i + 0.5) * w - 12
        slope = -0.078 * x
        top = 9.1 - 0.039 * (x * x + w * w / 4)
        box("Roof", 1, x, 0, top, w, 38.4, 0.22, slope)
        box("UpperWall", 0, x, 0, (top - 0.99) / 2, w, 38, top + 0.81, slope, True)
        if lod < 3:
            for end in [-1, 1]:
                box("Eave", 2, x, 19.2 * end, top - 0.05, w, 0.18, 0.38, slope)
        if lod == 0:
            for j in range(9):
                box(
                    "RoofBands",
                    10,
                    x,
                    (j - 4) * 4.5,
                    top + 0.123,
                    w,
                    0.095,
                    0.105,
                    slope,
                )
    box("WingCap", 2, 0, 19.38, 8.11, 26.24, 1.57, 0.24)
    box("Track", 3, 0, 19.36, 7.13, 26, 1.28, 1.9)
    for side in [-1, 1]:
        box("Wing", 0, side * 10.5, 19.36, 2.73, 5, 1.28, 7.26)
        if lod < 3:
            box("Plinth", 6, side * 10.5, 20.025, 0.12, 5, 0.14, 1.53)
            box("Haunch", 9, side * 12, 0, 0.71, 0.51, 38.04, 3.19)
            box("Recess", 2, side * 8.04, 19.44, 3.08, 0.13, 1.13, 6.24)
            if lod < 2:
                box("Drain", 3, side * 12.37, 18.48, 1.71, 0.16, 0.16, 3.94)
                for j in range(10):
                    box(
                        "Posts",
                        6,
                        side * 12.04,
                        (j - 4.5) * 3.9,
                        2.79,
                        0.16,
                        0.21,
                        1.15,
                    )
                for j in range(6):
                    box(
                        "Cladding",
                        14,
                        side * (8.33 + j * 0.85),
                        20.04,
                        3.56,
                        0.044,
                        0.12,
                        5.26,
                    )
    for i in range(4):
        x = (i - 1.5) * 4
        y = 19.16 + (i % 2) * 0.1
        box("Doors", 4 + i % 2, x, y, 2.86, 3.96, 0.17, 6.65)
        if lod < 3:
            box("Kick", 6, x, y + 0.11, 0.12, 3.98, 0.13, 0.73)
            box("Stile", 2, x - 1.94, y + 0.08, 3, 0.08, 0.17, 6.17)
        if not lod:
            for k in range(9):
                box("Ribs", 6, x + (k - 4) * 0.41, y + 0.092, 3.29, 0.035, 0.061, 5.67)
    if lod < 2:
        for side in [-1, 1]:
            box("LampMount", 2, side * 1.25, 20.19, 7.11, 0.94, 0.49, 0.11)
            for j in [-1, 1]:
                box("Lamp", 10, side * 1.25 + j * 0.19, 20.41, 7.25, 0.28, 0.26, 0.19)
        for j in range(7):
            box("Rear", 6, (j - 3) * 3.1, -19.04, 2.18, 0.137, 0.16, 5.64)


def facade():
    # X spans the opening. Front apron is +Y. Preserve the curved crown at distance.
    full = asset.endswith("MainArc") and "--full-span" in sys.argv
    radius = 36 if full else 30
    if full:
        # Leave the side wings and the recessed lower wall at their original footprint.
        box("Core", 0, 0, -1.6, 5.91, 60, 54.8, 13.62)
    n = (20, 12, 8, 4)[lod]
    for i in range(n):
        w = 2 * radius / n
        x = (i + 0.5) * w - radius
        crown = 2.75 if asset.endswith("MainBow") else 3.6
        rise = -2 * crown * x / radius**2
        top = 13.4 + crown - crown / radius**2 * (x * x + w * w / 4)
        box("Roof", 1, x, -1.6, top, w, 55.8, 0.32, rise)
        if full:
            # Wall top follows the underside. The continuous frieze spans the two wings.
            box(
                "UpperWall",
                0,
                x,
                -1.5,
                (top + 12.58) / 2,
                w,
                55,
                top - 12.86,
                rise,
                True,
            )
        else:
            box(
                "UpperWall",
                0,
                x,
                -1.6,
                (top - 1.04) / 2,
                w,
                54.8,
                top + 0.76,
                rise,
                True,
            )
        if lod < 3:
            for side in [-1, 1]:
                box("Eave", 2, x, -1.6 + side * 27.76, top - 0.084, w, 0.39, 0.49, rise)
        if lod == 0:
            for j in range(3):
                dx = (j - 1) * w / 3
                box(
                    "StandingSeam",
                    10,
                    x + dx,
                    -1.6,
                    top + 0.17 + dx * rise,
                    0.05,
                    55.71,
                    0.068,
                    rise,
                )
    for s in [-1, 1]:
        box("Wing", 8, s * 32.9, -1.5, 5.91, 6.2, 55, 13.62)
        if full:
            box("WingCap", 2, s * 36.09, -1.6, 13.30, 0.32, 55.8, 0.42)
        else:
            box("WingCap", 10, s * 32.9, -1.5, 12.82, 6.49, 55.41, 0.28)
        flush = full and "--flush" in sys.argv and lod < 3
        if flush:
            flush_pocket(s)
        else:
            box("Pocket", 6, s * 25.5, 27.31, 4.13, 9, 3.38, 10.06)
        if lod < 3:
            if lod < 2:
                if not full:
                    box("Parapet", 8, s * 35.94, -1.5, 13.11, 0.18, 55.15, 0.37)
                    for y in [-9.3, 12.3]:
                        box("StairCrown", 8, s * 32.91, y, 13.94, 5.67, 4.81, 2.19)
                        box("CrownEdge", 2, s * 32.91, y, 15.08, 5.9, 5.04, 0.15)
                for j in range(7):
                    y = -21.1 + 7.5 * j
                    for z in [6.82, 11.24]:
                        box("AirSlot", 3, 36.05 * s, y, z, 0.18, 0.4, 0.21)
            if not flush:
                box("Plinth", 9, s * 25.5, 29.02, 0.13, 9, 0.12, 1.88)
            box("Jamb", 2, s * 21.03, 28.31, 4.42, 0.26, 1.53, 9.59)
            box("Skirt", 9, s * 36.02, -1.5, 0.12, 0.12, 55.1, 1.91)
            for j in range(7):
                y = -24 + j * 7.5
                box("Pilasters", 14, s * 36.09, y, 6, 0.29, 0.39, 13.4)
                if lod == 2:
                    for z in (5.7, 10.1):
                        box("Glass", 11, s * 36.045, y + 2.9, z, 0.14, 3.56, 1.67)
                if lod < 2:
                    for z in (5.7, 10.1):
                        box("Glass", 11, s * 36.045, y + 2.9, z, 0.14, 3.56, 1.67)
                        box("Sill", 10, s * 36.14, y + 2.9, z - 0.91, 0.35, 3.9, 0.17)
                        if lod == 0:
                            for k in [-1, 0, 1]:
                                box(
                                    "Mullions",
                                    8,
                                    s * 36.14,
                                    y + 2.9 + k * 0.9,
                                    z,
                                    0.09,
                                    0.086,
                                    1.69,
                                )
                    box("Drain", 6, s * 36.19, y + 0.39, 5.99, 0.18, 0.18, 12.43)
            if lod < 3:
                for z in [5.7, 10.1]:
                    box("WingLights", 11, s * 33, 26.06, z, 3.62, 0.15, 1.62)
                box("Corner", 2, s * 35.97, 25.98, 6.15, 0.25, 0.25, 13.1)
    box("Track", 3, 0, 27.5, 9.06, 60.4, 3.61, 0.56)
    box("Shadow", 7, 0, 26.16, 4.04, 42.5, 0.59, 9.8)
    leaves = (12, 8, 4, 2)[lod]
    for i in range(leaves):
        width = 42 / leaves
        x = (i + 0.5) * width - 21
        y = 26.65 + 0.11 * (i % 2)
        box("Leaves", (4, 5, 15)[i % 3], x, y, 4.09, width - 0.047, 0.24, 9.62)
        if lod < 2:
            box("Kick", 6, x, y + 0.13, 0.13, width - 0.05, 0.092, 1.54)
            box("Gasket", 3, x - width / 2 + 0.04, y + 0.146, 4.43, 0.105, 0.087, 8.99)
            if not lod:
                for dx in [-1.4, 0, 1.4]:
                    box("Battens", 14, x + dx, y + 0.14, 4.69, 0.051, 0.062, 7.95)
    if lod < 2:
        for j in range(6):
            x = (j - 2.5) * 7.6
            box("Vent", 8, x, 26.37, 11.53, 1.72, 1.42, 1.22)
            for side in [-1, 1]:
                box(
                    "VentCap",
                    8,
                    x + side * 0.43,
                    26.42,
                    12.18,
                    0.86,
                    1.48,
                    0.18,
                    -side * 0.23,
                )
            box("Grille", 7, x, 27.1, 11.43, 1.49, 0.09, 0.8)
            if not lod:
                for k in range(5):
                    box("Louvers", 6, x, 27.2, 11.13 + k * 0.153, 1.48, 0.18, 0.065)
        for x in [-15, 0, 15]:
            box("Brackets", 2, x, 26.39, 12.44, 0.19, 1.71, 0.21)
            box("Lights", 8, x, 27.18, 12.27, 0.68, 0.51, 0.29)
        for x in [-27, 27]:
            box("ServiceDoor", 6, x, -29.07, 1.33, 1.61, 0.19, 2.92)
            box("DoorHead", 2, x, -29.34, 2.91, 1.94, 0.87, 0.15)
        for j in range(15):
            box("RearPosts", 14, (j - 7) * 4, -29.08, 5.93, 0.24, 0.24, 13.28)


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
    if asset.endswith("MainVault"):
        vault()
    else:
        facade()
    finish()
bpy.ops.wm.save_as_mainfile(filepath=str(dest / f"{asset}.blend"), relative_remap=False)
