# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a recessed low-rise with repeated hip roofs. Metres, +Y north-facing."""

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


def hip(x, y, w, d, cell):
    # Slab, four hipped slopes and a longitudinal ridge, closed underside.
    vs, fs, uv = parts["Hips" if lod < 3 else "Envelope"]
    start = len(vs)
    a, b = w / 2, d / 2
    ridge = b - 0.72 * a
    for z in (4.1, 4.33):
        for dx, dy in [(-a, -b), (a, -b), (a, b), (-a, b)]:
            vs.append(Vector((x + dx, y + dy, z)))
    for dy in [-ridge, ridge]:
        vs.append(Vector((x, y + dy, 6.24)))
    for face in [
        (3, 2, 1, 0),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
        (4, 5, 8),
        (5, 6, 9, 8),
        (6, 7, 9),
        (7, 4, 8, 9),
    ]:
        fs.append(tuple(start + i for i in face))
        for i in face:
            v = vs[start + i]
            s = (v.x - x) / w + 0.5
            t = (v.y - y) / d + 0.5
            if min(face) < 4 and max(face) >= 4:
                s = float(i in (face[1], face[2]))
                t = float(i >= 4)
            uv.append(
                (
                    (512 * (cell % 2) + 8 + 496 * s) / 1024,
                    1 - (520 + 496 * (1 - t)) / 1024,
                )
            )
    if lod < 2:
        block("Ridge", 1, x, y, 6.24, 0.22, 2 * ridge + 0.13, 0.14)


def build():
    for side in (-1, 1):
        block("Wings", [4, 3, 3, 6, 7, 6], side * 17.5, 8, 1.98, 21, 20, 4.37)
        for j in (0, 1):
            hip(side * (12 + 11 * j), 8, 11, 20.96, 8 + j)
    for j in range(4):
        block(
            "Rear",
            [4, 3, 6, 3, 3, 3],
            (j - 1.5) * 13.99,
            -10.05,
            1.96,
            13.99,
            16.1,
            4.35,
        )
    for j in range(5):
        hip((j - 2) * 11.4, -10.48, 11.4, 16, 8 + j % 2)
    block("Link", [4, 8, 3, 3, 2, 3], 0, 4.72, 2.08, 14, 14.56, 4.54)
    block("Entrance", 5, 0, 12.04, 1.5, 3.8, 0.14, 3)
    block("Eave", 1, 0, 12.48, 3.28, 5.2, 1.1, 0.21)
    if lod < 3:
        for side in (-1, 1):
            block("Plinth", 4, side * 17.5, 8, 0.14, 21.18, 20.16, 0.46)
            for j in (0, 1):
                block("Fascia", 1, side * (12 + 11 * j), 18.44, 4.16, 10.97, 0.16, 0.28)
    if lod < 2:
        for side in (-1, 1):
            for k in range(5):
                x = side * (9.1 + 4.2 * k)
                block("Sills", 2, x, 18.07, 1.04, 2.99, 0.22, 0.115)
                if lod == 0:
                    for sign in (-1, 1):
                        block(
                            "Trim", 3, x + sign * 1.41, 18.045, 2.1, 0.105, 0.14, 2.22
                        )
            block("Drain", 4, side * 27.88, 18.12, 2.14, 0.16, 0.19, 4.06)
            block("Vent", 1, side * 3, 4, 4.61, 1.25, 1.09, 0.61)
            block("Cap", 3, side * 3, 4, 4.98, 1.41, 1.26, 0.16)
            if lod == 0:
                for j in range(6):
                    block(
                        "Mullion",
                        2,
                        side * (0.05 + 0.34 * j),
                        12.12,
                        1.49,
                        0.055,
                        0.05,
                        2.9,
                    )


for lod in range(4):
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    col.hide_viewport = col.hide_render = lod != 0
    parts = defaultdict(lambda: ([], [], []))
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
