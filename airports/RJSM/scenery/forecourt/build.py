# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate separate local-origin, four-LOD working models."""

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
root = Path(sys.argv[-1]).resolve()
spec = json.loads((HERE / "dimensions.json").read_text())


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


def slat(group, tile, x, y, z, w, d, h, angle):
    box(group, tile, x, y, z, w, d, h)
    for p in parts[(group, False)][0][-8:]:
        a, b = p.y - y, p.z - z
        p.y = y + a * math.cos(angle) - b * math.sin(angle)
        p.z = z + a * math.sin(angle) + b * math.cos(angle)


def facade():
    if name == "BusRoof":
        # Curved return at the back of the cantilever.
        n = [12, 7, 4, 2][lod]
        for j in range(n):
            t = math.pi * (j + 0.5) / (2 * n)
            slat(
                "Soffit",
                1,
                0,
                0.67 + 0.57 * math.sin(t),
                2.55 + 0.57 * math.cos(t),
                16,
                1.14 * math.tan(math.pi / (4 * n)),
                0.085,
                -t,
            )
        box("Canopy", 1, 0, -0.305, 3.12, 16, 1.95, 0.085)
        box("Eaves", 0, 0, -1.258, 3.113, 16, 0.06, 0.154)
        for k in range(6):
            x = -7.9 + 3.16 * k
            box("Columns", 0, x, 1.24, 1.025, 0.09, 0.083, 3.15)
            if lod <= 2:
                box("Feet", 2, x, 1.24, 0.205, 0.139, 0.138, 0.114)
                box("Arms", 0, x, -0.30, 3.022, 0.087, 1.94, 0.106)
                for j in range(n):
                    t = math.pi * (j + 0.5) / (2 * n)
                    slat(
                        "Ribs",
                        0,
                        x,
                        0.67 + 0.49 * math.sin(t),
                        2.55 + 0.49 * math.cos(t),
                        0.09,
                        0.98 * math.tan(math.pi / (4 * n)),
                        0.086,
                        -t,
                    )
            if lod < 2 and k < 5:
                box("Battens", 2, x + 1.58, -0.27, 3.008, 1.37, 0.152, 0.11)
                box("Diffusers", 3, x + 1.58, -0.27, 2.944, 1.26, 0.106, 0.026)
            if not lod:
                box("Gussets", 2, x, 1.176, 2.548, 0.106, 0.075, 0.25)
                for offset in (-0.045, 0.045):
                    box("Bolts", 4, x + offset, 1.179, 0.27, 0.022, 0.022, 0.024)
        if not lod:
            for j in range(95):
                box("Seams", 2, -7.88 + j * 0.167, -0.30, 3.075, 0.012, 1.936, 0.018)
    elif name == "BusScreen":
        box("Lower", 5, 0, 0, 0.45, 16, 0.058, 2)
        box("Upper", 6, 0, 0, 1.946, 16, 0.054, 1)
        for i in range([9, 9, 5, 2][lod]):
            x = -7.95 + 15.9 * i / ([9, 9, 5, 2][lod] - 1)
            box("Posts", 0, x, 0, 0.958, 0.082, 0.124, 3.016)
        for z in [0.2, 1.44, 1.95, 2.45] if lod < 2 else [1.44, 2.45]:
            box("Rails", 0, 0, 0, z, 16, 0.093, 0.06)
        if lod < 2:
            for j in range(1, 96 if not lod else 32):
                box(
                    "Flutes",
                    1,
                    -8 + 16 * j / (96 if not lod else 32),
                    -0.032,
                    0.81,
                    0.026,
                    0.017,
                    1.19,
                )
    elif name == "BusPost":
        for y in [-0.225, 0.225]:
            box("Frame", 4, 0, y, 0.79, 0.095, 0.055, 2.68)
            if lod < 2:
                box("Shoes", 2, 0, y, 0.182, 0.14, 0.094, 0.067)
        box("Board", 4, 0, 0, 1.574, 0.082, 0.418, 1.09)
        if lod < 3:
            for z, h, tile in [(1.825, 0.517, 8), (1.31, 0.46, 9)]:
                box("Graphics", 4, 0, 0, z, 0.091, 0.381, h)
                for f in (3, 5):
                    parts[("Graphics", False)][2][f - 6] = tile
        if lod < 2:
            box("Cap", 2, 0, 0, 2.139, 0.112, 0.519, 0.032)
            box("Notice", 7, 0, 0, 0.964, 0.106, 0.498, 0.193)
        if not lod:
            for y in (-0.196, 0.196):
                box("Trim", 2, 0, y, 1.313, 0.101, 0.014, 0.482)
                for z in (1.1, 1.51):
                    box("Fixings", 0, -0.053, y, z, 0.012, 0.02, 0.02)
    else:
        box("Base", 10 if lod < 3 else 11, 0, 0, -0.217, 16, 3.08, 0.666)
        if lod == 3:
            return
        for y, d, tile in [
            (-1.443, 0.194, 2),
            (-0.47, 1.75, 11),
            (0.56, 0.31, 12),
            (1.129, 0.826, 11),
        ]:
            box("Paving", tile, 0, y, 0.131, 16, d, 0.03)
        if lod < 2:
            for j in range(1, 16):
                box("Joints", 13, -8 + j, 0, 0.146, 0.008, 3.056, 0.002)
        if not lod:
            for i in range(2):
                for j in range(5):
                    box(
                        "Landing",
                        12,
                        -3.86 + 0.30 * i,
                        -0.335 + 0.30 * j,
                        0.149,
                        0.293,
                        0.293,
                        0.006,
                    )
            for j in range(53):
                box("Tactile", 14, -7.8 + 0.30 * j, 0.56, 0.149, 0.275, 0.28, 0.006)


def adjust_xp04():
    """Shorten the rear return without moving the road edge or lighting."""
    for ob in bpy.data.objects:
        group = ob.name.split("_")[2]
        if group in {"Columns", "Feet", "Gussets", "Bolts", "Soffit", "Ribs"}:
            ob.location.y -= 0.12
        elif group in {"Canopy", "Arms", "Seams"}:
            for v in ob.data.vertices:
                if v.co.y > 0:
                    v.co.y -= 0.06
                else:
                    v.co.y += 0.06
            ob.location.y -= 0.06
            ob.data.update()
        else:
            assert group in {"Eaves", "Battens", "Diffusers"}


xp04 = sys.argv[-2:-1] == ["--xp04"]
if xp04 and any((root / name / f"RJSM_{name}.blend").exists() for name in spec):
    raise FileExistsError("Use a new XP04 output directory")

for name in spec:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dest = root / name
    asset = "RJSM_" + name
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
        if name == "BusPlatform":
            # Stop short of the F02 kerb and close the west end by the u sidewalk.
            for group in ("Base", "Paving"):
                if (group, False) in parts:
                    for vertex in parts[(group, False)][0]:
                        vertex.x *= 16.56 / 16
                        vertex.y *= 0.955
            for group in ("Joints", "Tactile", "Landing"):
                if (group, False) in parts:
                    for vertex in parts[(group, False)][0]:
                        vertex.y *= 0.955
        finish()
    if xp04 and name == "BusRoof":
        adjust_xp04()
    bpy.ops.wm.save_as_mainfile(
        filepath=str(dest / f"{asset}.blend"), relative_remap=False
    )
