# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a long, stepped-eave background block. Metres, +Y north-facing."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

folder = Path(sys.argv[-1]).resolve()
asset = json.loads((folder / "manifest.json").read_text())["asset"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.filepath = "//renders/"
for key in (
    "00_Reference",
    "10_LOD0",
    "20_LOD1",
    "30_LOD2",
    "40_LOD3",
    "90_QA_Helpers",
):
    scene.collection.children.link(bpy.data.collections.new(key))
mat = bpy.data.materials.new("M_" + asset + "_Opaque")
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
    name = f"T_{asset}_Opaque_{suffix}.png"
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.location = (-810, 540 - i * 320)
    tex.image = bpy.data.images.new(name, 1, 1)
    tex.image.source = "FILE"
    tex.image.filepath_raw = "//textures/" + name
    if i in (1, 2, 3):
        tex.image.colorspace_settings.name = "Non-Color"
    output = tex.outputs[0]
    if i == 3:
        nm = tree.nodes.new("ShaderNodeNormalMap")
        nm.location = (-480, -370)
        tree.links.new(output, nm.inputs["Color"])
        output = nm.outputs[0]
    tree.links.new(output, bs.inputs[slot])


def block(label, tile, x, y, z, w, d, h, slope=0, wedge=False):
    group = (
        label
        if lod < 2
        else (
            "Envelope"
            if lod == 3
            else ("Roof" if label in ["Sheet", "Capping", "Ridge"] else "Facade")
        )
    )
    verts, faces, uv = parts[group]
    start = len(verts)
    for c in (-1, 1):
        for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            offset = 0 if wedge and c < 0 else b * slope * d / 2
            verts.append(Vector((x + a * w / 2, y + b * d / 2, z + c * h / 2 + offset)))
    for j, order in enumerate(
        (
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        )
    ):
        faces.append(tuple(start + k for k in order))
        cell = tile[j] if isinstance(tile, list) else tile
        u0 = (cell % 2) * 512 + 8
        v0 = (cell // 2) * 128 + 8
        for s, t in ((0, 0), (1, 0), (1, 1), (0, 1)):
            uv.append(
                (
                    (u0 + 496 * s) / 1024,
                    1 - (v0 + (496 if cell >= 8 else 112) * (1 - t)) / 1024,
                )
            )


def build():
    # Eight facade modules retain the same window rhythm across LODs.
    for i in range(8):
        x = (i - 3.5) * 13.75
        block("Bays", [4, 2, 6 + i % 2, 3, 7 - i % 2, 3], x, 0, 5.05, 13.75, 20, 10.3)
    block("Foot", 4, 0, 0, -0.395, 110.12, 20.12, 0.91)
    for side in (-1, 1):
        block("Gable", 3, 0, side * 5, 10.49, 109.96, 10.0, 1.17, -side * 0.112, True)
        count = (8, 4, 2, 1)[lod]
        for i in range(count):
            block(
                "Sheet",
                0 if lod < 2 else 8,
                (i + 0.5 - count / 2) * 112 / count,
                side * 5.5,
                11.02,
                112 / count,
                11,
                0.29,
                -side * 0.112,
            )
        if lod < 3:
            block("Capping", 5, 0, side * 10.97, 10.303, 112.07, 0.18, 0.38)
        for x in (-26.125, 26.125):
            block("PorchRoof", 1, x, side * 11.04, 3.18, 5.8, 2.4, 0.24, -side * 0.05)
            block("Entry", 5, x, side * 10.15, 1.44, 3.35, 0.42, 3.07)
            if lod < 2:
                for s in (-1, 1):
                    block("Pier", 2, x + s * 2.47, side * 11.84, 1.31, 0.29, 0.29, 3.51)
                    block("Jamb", 3, x + s * 1.61, side * 10.34, 1.45, 0.18, 0.28, 3.25)
                block("Transom", 1, x, side * 10.37, 2.4, 3.23, 0.1, 0.12)
        if lod < 2:
            for k in range(9):
                x = (k - 4) * 13.75
                block("Pilaster", 2, x, side * 10.025, 5.08, 0.32, 0.22, 10.34)
                if lod == 0:
                    block(
                        "Rainpipe", 1, x + 0.27, side * 10.175, 5.1, 0.105, 0.109, 10.46
                    )
                    for z in (1.1, 4.6, 8.1):
                        block(
                            "Brackets", 5, x + 0.27, side * 10.14, z, 0.15, 0.22, 0.055
                        )
            for z in (3.37, 6.8):
                block("Course", 3, 0, side * 10.035, z, 110, 0.17, 0.14)
            if lod == 0:
                for i in range(40):
                    x = (i - 19.5) * 2.75
                    for floor in range(3):
                        if floor == 0 and abs(abs(x) - 26.125) < 2:
                            continue
                        block(
                            "Sills",
                            2,
                            x,
                            side * 10.065,
                            0.79 + floor * 10.3 / 3,
                            1.95,
                            0.23,
                            0.105,
                        )
                for k in range(1, 8):
                    block(
                        "Lap",
                        1,
                        (k - 4) * 14,
                        side * 5.5,
                        11.18,
                        0.087,
                        10.95,
                        0.049,
                        -side * 0.112,
                    )
        if lod < 2:
            for end in (-1, 1):
                block(
                    "Rake",
                    1,
                    end * 55.98,
                    side * 5.5,
                    10.91,
                    0.14,
                    11,
                    0.35,
                    -side * 0.112,
                )
    if lod < 3:
        block("Ridge", 1, 0, 0, 11.81, 112.1, 0.44, 0.135)
    if lod < 2:
        for end in (-1, 1):
            for y in (-5, 5):
                block("EndLights", 5, end * 55.03, y, 5.27, 0.095, 1.04, 7.64)
                for z in (3.37, 6.8):
                    block("Spandrel", 2, end * 55.09, y, z, 0.12, 1.1, 1.4)


for lod in range(4):
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    col.hide_viewport = col.hide_render = lod != 0
    parts = defaultdict(lambda: ([], [], []))
    if asset.endswith("Court"):
        sys.path.insert(0, str(Path(__file__).parent))
        from court import court

        court(block, lod)
    else:
        build()
    for label, (vs, fs, uv) in parts.items():
        name = f"{asset}_{label}_LOD{lod}"
        m = bpy.data.meshes.new(name)
        centre = sum(vs, Vector()) / len(vs)
        m.from_pydata([v - centre for v in vs], [], fs)
        assert not m.validate()
        m.materials.append(mat)
        layer = m.uv_layers.new(name="UVMap")
        for loop, value in zip(layer.data, uv, strict=True):
            loop.uv = value
        obj = bpy.data.objects.new(name, m)
        obj.location = centre
        col.objects.link(obj)
for screen in bpy.data.screens:
    for area in screen.areas:
        for sp in area.spaces:
            if sp.type == "FILE_BROWSER" and sp.params:
                sp.params.directory = b"_" * 1022
                sp.params.directory = b"//"
dest = folder / (asset + ".blend")
assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest), relative_remap=False)
