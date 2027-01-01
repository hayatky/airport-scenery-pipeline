# SPDX-License-Identifier: GPL-3.0-or-later
"""North scenery buildings, metres. Front faces local -Y."""

import json
import sys
from collections import defaultdict
from math import cos, pi, sin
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


def face(part, ids, tile, coords=((0, 0), (1, 0), (1, 1), (0, 1))):
    _, faces, uv = parts[part]
    faces.append(ids)
    x = 512 if tile == 1 or tile >= 3 else 0
    y = 0 if tile < 2 else 512 + max(0, tile - 3) * 64
    h = 496 if tile < 3 else 48
    uv.extend(
        ((x + 8 + 496 * s) / 1024, 1 - (y + 8 + h * (1 - t)) / 1024) for s, t in coords
    )


def points(part, xyz):
    vs = parts[part][0]
    k = len(vs)
    vs.extend(Vector(v) for v in xyz)
    return k


def box(part, tile, x, y, z, w, d, h, slope=0):
    k = points(
        part,
        [
            (x + i * w / 2, y + j * d / 2, z + b * h / 2 + slope * i * w / 2)
            for b in (-1, 1)
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ],
    )
    for n, f in enumerate(
        [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ]
    ):
        face(part, tuple(k + i for i in f), tile[n] if isinstance(tile, list) else tile)


def curve(w, h, base):
    return [
        (-w * cos(i * pi / segments), base + h * sin(i * pi / segments))
        for i in range(segments + 1)
    ]


def vault(part, tile, y0, y1, rise, width, thickness, ground):
    # Closed section. Both ends and the reveals share perimeter vertices.
    edges = []
    for t in (0, thickness):
        r = width - t
        edges.append([(-r, ground), *curve(r, rise - t, knee), (r, ground)])
    k = points(
        part,
        [
            (edge[i][0], y, edge[i][1])
            for i in range(len(edges[0]))
            for edge in edges
            for y in (y0, y1)
        ],
    )
    last = k + 4 * (segments + 2)
    for i in range(segments + 2):
        a = k + i * 4
        u = max(0, i - 1) / segments
        v = min(i, segments) / segments
        if 0 < i <= segments:
            face(part, (a, a + 4, a + 5, a + 1), tile, ((u, 0), (v, 0), (v, 1), (u, 1)))
        else:
            face(part, (a, a + 4, a + 5, a + 1), 5)
        face(part, (a + 2, a + 3, a + 7, a + 6), 4)
        face(part, (a, a + 2, a + 6, a + 4), 3)
        face(part, (a + 1, a + 5, a + 7, a + 3), 5)
    face(part, (k, k + 1, k + 3, k + 2), 4)
    face(part, (last, last + 2, last + 3, last + 1), 4)


def wall(part, tile, y0, y1, w, h):
    # One contiguous UV island for each elevation, all quads.
    path = curve(w, h, knee)
    k = points(
        part, [(x, y, z) for x, top in path for y in (y0, y1) for z in (-0.68, top)]
    )
    for i in range(segments):
        a = k + i * 4
        u, v = [
            (0.5 + x / (2 * w), (z + 0.68) / (knee + h + 0.68))
            for x, z in path[i : i + 2]
        ]
        face(part, (a, a + 4, a + 5, a + 1), tile, ((u[0], 0), (v[0], 0), v, u))
        face(part, (a + 2, a + 3, a + 7, a + 6), 2, ((u[0], 0), u, v, (v[0], 0)))
        face(part, (a + 1, a + 5, a + 7, a + 3), 5)
        face(part, (a, a + 2, a + 6, a + 4), 4)
    face(part, (k, k + 1, k + 3, k + 2), 4)
    a = k + segments * 4
    face(part, (a, a + 2, a + 3, a + 1), 4)


def shelter(bay):
    w, d, h = (11.55, 19, 6.0) if bay else (10.65, 18, 6.85)
    front = -d + (2.65 if bay else 1.32)
    vault("Vault", 0, -d + 0.2, d - 0.24, h, w, 0.66, -0.9)
    wall("Doors", 1, front, front + 0.33, w - 0.57, h - 0.57)
    wall("Back", 2, d - 1.01, d - 0.72, w - 0.59, h - 0.59)
    if lod < 3:
        vault("Portal", 3, -d, -d + 0.64, h + 0.17, w + 0.17, 0.94, -0.74)
        vault("RearBand", 5, d - 0.47, d, h + 0.09, w + 0.09, 0.82, -0.79)
    else:
        return
    for s in (-1, 1):
        box("Plinth", 5, s * (w - 0.03), 0, 0.14, 0.55, 2 * d - 0.66, 1.45)
        box("Edge", 3, s * (w - 0.06), 0, knee - 0.16, 0.37, 2 * d - 1, 0.26)
        box("GatePost", 4, s * (w - 1.04), front - 0.07, 1.93, 0.3, 0.33, 5.11)
    box("Centre", 4, 0, front - 0.085, 3.49, 0.22, 0.2, 7.15)
    box("Head", 5, 0, front - 0.11, 5.65, 15.5, 0.29, 0.3)
    box("Threshold", 4, 0, front - 0.045, 0.08, 18, 0.13, 0.6)
    if bay:
        for s in (-1, 1):
            box("Cheek", 5, s * 11.54, -16.1, 1.38, 0.92, 5.69, 4.01)
    if lod == 2:
        return
    ribs = 4 if bay else 6
    for j in range(1, ribs):
        y = -d + 2 * d * j / ribs
        vault(
            "Hoop",
            9 if not bay else 10,
            y - 0.083,
            y + 0.083,
            h + 0.065,
            w + 0.065,
            0.113,
            knee - 0.35,
        )
    for s in (-1, 1):
        box("Gasket", 4, s * 4.5, front - 0.037, 2.89, 8.64, 0.105, 0.125)
        box("Fascia", 6, s * 3.84, front - 0.259, 5.74, 7.61, 0.12, 0.095)
        box("BackVent", 7, s * 2.1, d - 0.65, 4.67, 2.1, 0.22, 0.95)
        box("VentCap", 3, s * 2.1, d - 0.49, 5.19, 2.36, 0.58, 0.12)
        leaves = 3 if bay else 6
        for j in range(1, leaves):
            box(
                "Stile",
                9 if not bay else 10,
                s * j * (w - 0.57) / leaves,
                front - 0.07,
                2.83,
                0.23 if bay else 0.105,
                0.16,
                5.39,
            )
        for j in range(7):
            box(
                "Pilaster",
                5,
                s * (w + 0.09),
                -d + 1.55 + j * (2 * d - 3.1) / 6,
                1.04,
                0.36,
                0.46,
                2.48,
            )
    vents = (-2.49, 2.49) if bay else (0,)
    span = 2.6 if bay else 4.27
    for x in vents:
        box("Vent", 7, x, front - 0.06, 6.59, span, 0.23, 0.72)
    if lod == 1:
        return
    for s in (-1, 1):
        box("Latch", 6, s * 0.35, front - 0.143, 1.43, 0.22, 0.35, 0.52)
        box("Grip", 4, s * 0.35, front - 0.32, 1.47, 0.084, 0.106, 0.36)
        for j in range(6):
            box("Blade", 9, s * 2.1, d - 0.51, 4.31 + j * 0.14, 2.05, 0.14, 0.045)
        for j in range(5):
            box(
                "PanelSeam",
                4,
                s * 4.65,
                front - 0.016,
                0.78 + j * 1.04,
                8.87,
                0.05,
                0.038,
            )
        for j in range(4):
            box(
                "Cleat",
                6,
                s * (w - 1.14),
                front - 0.24,
                0.9 + j * 1.01,
                0.31,
                0.16,
                0.18,
            )
    for x in vents:
        for j in range(5):
            box(
                "BladeFront",
                5,
                x,
                front - 0.2,
                6.31 + j * 0.14,
                span + 0.05,
                0.11,
                0.042,
            )
        box("WeatherLip", 6, x, front - 0.34, 6.99, span + 0.38, 0.74, 0.105)


def hall():
    box("Wall", [5, 10, 2, 9, 2, 9], -3, 0, 2.67, 24, 15.98, 6.96)
    box("Wing", 9, 12.09, 1, 1.68, 6.36, 12, 4.89)
    box("WingRoof", 5, 12.16, 1, 4.2, 6.64, 12.44, 0.32)
    for s in (-1, 1):
        box("Roof", 0, -3 + s * 6.24, 0, 6.15, 12.48, 17, 1.12, -s * 0.086)
    box("Garage", 1, -8, -8.07, 2.39, 10.92, 0.22, 4.98)
    for y in (-8, 8):
        box("Windows", 8, 2.85, y, 2.68, 9.2, 0.17, 1.58)
    if lod == 3:
        return
    box("Base", 5, -3, 0, 0.07, 24.36, 16.21, 1.16)
    box("Ridge", 6, -3, 0, 7.268, 0.42, 16.96, 0.13)
    box("Door", 4, 12.09, -5.05, 1.34, 1.65, 0.25, 2.84)
    box("Canopy", 6, 12.09, -5.7, 2.98, 3.72, 1.95, 0.21)
    box("Rail", 6, -8, -8.18, 4.93, 11.44, 0.6, 0.25)
    for s in (-1, 1):
        box("Jamb", 3, -8 + s * 5.56, -8.12, 2.33, 0.33, 0.44, 5)
        box("Frieze", 6, -3 + s * 12.31, 0, 5.12, 0.24, 16.91, 0.38)
    if lod == 2:
        return
    for s in (-1, 1):
        for j in range(7):
            box("Frame", 3, -1.75 + j * 9.2 / 6, s * 8.114, 2.68, 0.12, 0.14, 1.72)
        for z in (1.87, 3.5):
            box("Sill", 3, 2.85, s * 8.15, z, 9.45, 0.35, 0.13)
        for j in range(1, 12):
            box(
                "Seam",
                9,
                -3 + s * 6.24,
                -8.5 + j * 17 / 12,
                6.72,
                12.35,
                0.062,
                0.06,
                -s * 0.086,
            )
    for x in (10.34, 13.84):
        box("Post", 5, x, -6.43, 1.19, 0.14, 0.14, 3.45)
    if lod == 0:
        box("Latch", 6, 12.62, -5.23, 1.12, 0.11, 0.16, 0.32)
        for j in range(16):
            box("Slat", 10, -8, -8.2, 0.33 + j * 0.28, 10.71, 0.07, 0.043)
        for s in (-1, 1):
            for y in (-7.6, 7.6):
                box("Pipe", 6, -3 + s * 12.06, y, 2.63, 0.18, 0.18, 5.71)


for lod in range(4):
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    col.hide_viewport = col.hide_render = lod != 0
    parts = defaultdict(lambda: ([], [], []))
    segments = (40, 24, 16, 8)[lod]
    knee = 2.71 if asset.endswith("Bay") else 2.35
    if asset.endswith("Hall"):
        hall()
    else:
        shelter(asset.endswith("Bay"))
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
