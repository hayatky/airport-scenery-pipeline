# SPDX-License-Identifier: GPL-3.0-or-later
"""Construct editable terminal modules in the reference group frame."""

import json
import sys
from itertools import pairwise
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from maps import CELLS, PAD, SIGNS, SIZE  # noqa: E402

ASSET = "ROMY_Terminal"
SPEC = json.loads((HERE / "spec.json").read_text())["design"]
OFFSET = Vector(SPEC["group_world_m"]) - Vector(SPEC["center_world_m"])
SIDES = (-1, 1)


class Parts:
    def __init__(self):
        self.points = []
        self.faces = []
        self.uvs = []

    def solid(self, points, faces):
        pts = list(map(Vector, points))
        center = sum(pts, Vector()) / len(pts)
        start = len(self.points)
        self.points.extend(p + OFFSET for p in pts)
        for indices, key in faces:
            corners = [pts[i] for i in indices]
            a, b, c = corners[:3]
            normal = (b - a).cross(c - a).normalized()
            if normal.dot(a - center) < 0:
                indices = indices[::-1]
                normal = -normal
                corners.reverse()
            self.faces.append(tuple(start + i for i in indices))
            # Horizontal eaves define U. Project the vertical onto each roof plane.
            u = Vector((0, 0, 1)).cross(normal).normalized()
            if u.length < 0.01:
                u = Vector((1, 0, 0))
            v = normal.cross(u)
            us = [p.dot(u) for p in corners]
            vs = [p.dot(v) for p in corners]
            x, y, r, bot = CELLS[key]
            w = r - x - 2 * PAD
            h = bot - y - 2 * PAD
            sx = w / (max(us) - min(us))
            sy = h / (max(vs) - min(vs))
            if key not in SIGNS and key not in {"night", "vent"}:
                sx = sy = min(sx, sy, 48 if key == "tile" else 64)
            for s, t in zip(us, vs, strict=True):
                self.uvs.append(
                    (
                        (x + PAD + (s - min(us)) * sx) / SIZE,
                        1 - (bot - PAD - (t - min(vs)) * sy) / SIZE,
                    )
                )

    def box(self, x, y, z, w, d, h, key="wall", front=None, back=None):
        pts = [
            (x + i * w / 2, y + j * d / 2, z + k * h)
            for k in (0, 1)
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        self.solid(
            pts,
            [
                ((0, 1, 2, 3), key),
                ((4, 5, 6, 7), key),
                ((0, 1, 5, 4), front or key),
                ((2, 3, 7, 6), back or key),
                ((1, 2, 6, 5), key),
                ((3, 0, 4, 7), key),
            ],
        )

    def beam(self, a, b, width, key="wall"):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        u = axis.cross(Vector((0, 0, 1))).normalized() * width / 2
        v = axis.cross(u)
        pts = [
            p + i * u + j * v
            for p in (a, b)
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        self.solid(
            pts,
            [
                (f, key)
                for f in [
                    (0, 1, 2, 3),
                    (4, 5, 6, 7),
                    (0, 1, 5, 4),
                    (1, 2, 6, 5),
                    (2, 3, 7, 6),
                    (3, 0, 4, 7),
                ]
            ],
        )

    def gable(self, x, y, z, w, d, rise, across=False, key="tile"):
        pts = [
            (x + j * d / 2, y + i * w / 2, z + h)
            if across
            else (x + i * w / 2, y + j * d / 2, z + h)
            for j in SIDES
            for i, h in [(-1, 0), (1, 0), (0, rise)]
        ]
        end = "glass" if key == "glass" else "wall"
        self.solid(
            pts,
            [
                ((0, 1, 2), end),
                ((3, 4, 5), end),
                ((0, 1, 4, 3), end),
                ((1, 2, 5, 4), key),
                ((2, 0, 3, 5), key),
            ],
        )

    def peak(self, loop, top):
        n = len(loop)
        self.solid(
            [*loop, top],
            [((0, i, i + 1), "wall") for i in range(1, n - 1)]
            + [((i, (i + 1) % n, n), "tile") for i in range(n)],
        )

    def link(self, col, name, material):
        label = f"{ASSET}_{name}_{col.name[3:]}"
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(self.points, [], self.faces)
        mesh.update()
        if mesh.validate():
            raise ValueError(label)
        uv = mesh.uv_layers.new(name="UVMap")
        for loop, point in zip(uv.data, self.uvs, strict=True):
            loop.uv = point
        # Internal cap chords have continuous UVs.
        edges = {}
        for poly in mesh.polygons:
            for i in poly.loop_indices:
                loop = mesh.loops[i]
                j = poly.loop_start + (i - poly.loop_start + 1) % poly.loop_total
                pair = {
                    loop.vertex_index: self.uvs[i],
                    mesh.loops[j].vertex_index: self.uvs[j],
                }
                edge = mesh.edges[loop.edge_index]
                edge.use_seam = edges.get(edge.index) != pair
                edges[edge.index] = pair
        mesh.materials.append(material)
        col.objects.link(bpy.data.objects.new(label, mesh))


def roofs(p, lod):
    roof = p["Roofs"]
    for s in SIDES:
        for name, outline, z, top in [
            (
                "Crown",
                [
                    (1.84, -26.86),
                    (3.76, -26.86),
                    (20.9, -10.83),
                    (20.9, -6.55),
                    (13.1, 8.31),
                    (1.84, 9.32),
                ],
                14.74,
                (7.12 * s, -8.74, 21.68),
            ),
            (
                "Hip",
                [(39.9, -30.6), (61, -10.8), (40.4, 7.41), (19.3, -9)],
                11.53,
                (39.9 * s, -9.2, 18.6),
            ),
            (
                "Porch",
                [(33.7, -39.52), (40.14, -32.72), (33.7, -26.53), (27.27, -32.72)],
                9.96,
                (33.7 * s, -32.72, 13.42),
            ),
        ]:
            if lod == 3 and name == "Porch":
                continue
            loop = [(x * s, y, z) for x, y in outline]
            p[name].peak(loop, top)
            if lod == 0:
                for a, b in pairwise([*loop, loop[0]]):
                    p["Ridges"].beam(a, top, 0.26, "ridge")
                    p["Fascia"].beam(a, b, 0.34)
                p["Finials"].box(*top, 0.23, 0.23, 1.73, "frame")
            if name == "Porch" and lod < 2:
                for k in SIDES:
                    p["Braces"].beam(
                        (s * 33.7 + k * 3.8, -28.3, 8.3),
                        (s * 33.7 + k * 3.8, -34, 9.96),
                        0.43,
                    )
            if name == "Crown" and lod < 3:
                for a, b in pairwise([*loop, loop[0]]):
                    x, y, _ = a
                    u, v, _ = b
                    p["Clerestory"].beam((x, y, 14.38), (u, v, 14.38), 0.57)
                    if lod < 2:
                        # Glazed clerestory directly under the folded eaves.
                        p["Glass"].solid(
                            [
                                (a, b, h)
                                for h in (10.36, 14.2)
                                for a, b in (
                                    (x, y),
                                    (u, v),
                                    (0.97 * u, 0.97 * v - 0.26),
                                    (0.97 * x, 0.97 * y - 0.26),
                                )
                            ],
                            [
                                (face, "glass")
                                for face in [
                                    (0, 1, 2, 3),
                                    (4, 5, 6, 7),
                                    (0, 1, 5, 4),
                                    (1, 2, 6, 5),
                                    (2, 3, 7, 6),
                                    (3, 0, 4, 7),
                                ]
                            ],
                        )
                    if lod == 0:
                        n = max(1, round(Vector((x - u, y - v)).length / 2.6))
                        for j in range(n):
                            p["Clerestory"].box(
                                x + (u - x) * j / n,
                                y + (v - y) * j / n,
                                10.3,
                                0.16,
                                0.16,
                                4.1,
                                "frame",
                            )
        if lod < 3:
            p["RoofDeck"].box(35.1 * s, -16.53, 10.34, 43, 25.4, 0.35)
        roof.gable(35.1 * s, -16.53, 10.68, 25.85, 43.45, 4.73, True)
        roof.gable(33.15 * s, 16, 9, 7.52, 45.7, 1.96, True)
        if lod < 3:
            roof.gable(56.7 * s, -11.1, 9.96, 10.4, 27.6, 2.56)
            roof.gable(33.7 * s, -27, 9.95, 15, 12.8, 3.85)
            p["VentEast" if s > 0 else "VentWest"].box(
                24 * s, 8.4, 10.36, 3, 2, 1.24, "vent"
            )
    if lod < 3:
        p["Glass"].gable(0, -8.74, 14.75, 38.1, 3.66, 5.45, True, "glass")
        if lod == 0:
            for j in range(-15, 16, 3):
                p["Skylight"].box(
                    0,
                    -8.74 + j * 1.19,
                    14.7 + 5.45 * (1 - abs(j / 16)),
                    3.74,
                    0.11,
                    0.12,
                    "frame",
                )
    if lod < 2:
        for y in (-22.5, 6):
            p["Clerestory"].box(0, y, 10.3, 20, 0.21, 4.44, "night")
    else:
        p["Clerestory"].box(0, -8.25, 10.3, 20, 28.5, 4.44, "night")
    p["Balcony"].box(0, -30, 9.55, 26, 5, 0.77)
    p["Signs"].box(0, -31.46, 11.35, 14.2, 0.27, 2.85, front="name")
    p["Balcony"].box(0, 16, 9, 20.6, 10, 1.4)
    p["Signs"].box(0, 21.15, 11.2, 11, 0.25, 2.1, back="apron")
    if lod < 3:
        for x in (-4, 4):
            for y in (-31.46, 21.04):
                p["Balcony"].box(x, y, 10, 0.16, 0.15, 2, "frame")


def canopy(p, lod):
    walk = p["Walkway"]
    for s in SIDES:
        walk.gable(41.85 * s, -52.9, 4.91, 5.65, 29.5, 1.53)
        if lod < 3:
            for j in range(6 if lod == 0 else 2):
                segments = 6 if lod == 0 else 2
                walk.gable(
                    s * (j + 0.5) * 104 / segments,
                    -68.1,
                    3.49,
                    5.8,
                    104 / segments,
                    1.54,
                    True,
                )
            for x in range(2, 105, (5, 10, 25)[lod]):
                for y in [-70.36, -65.84] if lod == 0 else [-68.1]:
                    walk.box(s * x, y, 0, 0.36, 0.36, 3.5)
            for y in range(-65, -39, (4, 8, 14)[lod]):
                for k in SIDES:
                    walk.box(s * 41.85 + 2.36 * k, y, 0, 0.4, 0.4, 4.92)
    if lod == 3:
        walk.gable(0, -68.1, 3.49, 5.8, 208, 1.54, True)
    bays = 9 if lod == 3 else 15
    width = 139.5 / bays
    for i in range(bays):
        x = (i - (bays - 1) / 2) * width
        if lod < 2 and abs(x) < 0.01:
            for side in SIDES:
                p["Canopy"].gable(3.45 * side, -33.9, 5.14, 2.95, 10.6, 1.36)
                p["Piers"].box(2.05 * side, -38.2, 0, 0.26, 0.32, 5.45)
            p["Glass"].gable(0, -33.9, 5.42, 4.16, 10.6, 2.01, key="glass")
            continue
        p["Canopy"].gable(x, -33.9, 5.14, width, 10.6, 2.47)
        if lod < 2:
            p["Ridges"].box(x, -33.9, 7.51, 0.31, 11.32, 0.27, "ridge")
            p["Canopy"].box(x, -38.2, 4.56, 9.3, 0.51, 0.58)
            p["Lamps"].box(x, -37.9, 4.48, 2.52, 0.23, 0.08, "lamp")
            if lod == 1:
                continue
            for k in SIDES:
                p["Fascia"].beam((x + 4.65 * k, -39.23, 4.94), (x, -39.23, 7.41), 0.29)
    if lod < 3:
        for i in range(16):
            x = (i - 7.5) * 9.3
            for y in [-38.2, -30.1] if lod < 2 else [-38.2]:
                p["Piers"].box(x, y, 0, 0.59, 0.62, 5.14)
                if lod == 0:
                    p["Piers"].box(x, y, 0, 0.76, 0.76, 0.46, "stone")
                    for k in SIDES:
                        p["Piers"].beam((x, y, 3.35), (x + 1.25 * k, y, 4.56), 0.26)


def envelope(p, lod):
    p["Foundation"].box(0, -8, -0.8, 118, 41, 0.82, "stone")
    if lod == 3:
        p["Envelope"].box(0, -8, 0.02, 118, 41, 10.28, "wall", "night", "night")
        p["Gallery"].box(0, 16, 4.39, 112, 6, 4.61, "night")
        return
    for side in SIDES:
        p["RoofDeck"].box(34 * side, -8, 9.94, 50, 41, 0.42)
        p["RoofDeck"].box(0, -8 + side * 17.5, 9.94, 18, 6, 0.42)
    p["Band"].box(0, -8, 9.65, 118.4, 41.5, 0.32, "band")
    for s in SIDES:
        p["EndWalls"].box(57.5 * s, -8, 0, 3, 41, 10)
        p["Mezzanine"].box(32 * s, -8, 4.67, 48, 41, 0.4, "floor")
        p["Stair"].box(61 * s, 4, 0, 4, 15, 8.7, "stone")
        p["Stair"].gable(61 * s, 4, 8.7, 5, 16, 1.8)
        if lod < 2:
            for j in range(12 if lod == 0 else 5):
                p["Louvers"].box(
                    63.1 * s,
                    4,
                    2 + j * (0.5 if lod == 0 else 1.2),
                    0.25,
                    12,
                    0.15,
                    "band",
                )
            for j in range(26 if lod == 0 else 10):
                n = 26 if lod == 0 else 10
                p["Steps"].box(
                    65 * s, -4 + j * 12 / n, 0, 3, 12 / n, 5.07 * (j + 1) / n, "stone"
                )
            p["Steps"].box(61 * s, 10, 4.67, 11, 4, 0.4)
        for y in (-25, 9):
            p["Mezzanine"].box(s * 4, y, 4.67, 8, 7, 0.4, "floor")
        if lod < 2:
            p["Rails"].box(s * 8, -8, 5.07, 0.08, 27, 1.12, "frame")
            for x in range(6, 55, 8 if lod == 0 else 16):
                for y in (-27, -13, 9) if lod == 0 else (-27, 9):
                    p["Columns"].box(s * x, y, 0, 0.62, 0.62, 10)
                for z in (4.53, 9.81):
                    for y in (-23, 5) if lod == 0 else (-23,):
                        p["Lamps"].box(s * x, y, z, 4, 0.6, 0.12, "lamp")
                for z in (0.03, 5.08) if lod == 0 else (0.03,):
                    p["Counters"].box(s * x, -18, z, 6, 1, 1, "stone")
                    p["Counters"].box(s * x, -18, z + 1, 6.2, 1.2, 0.12, "frame")
                    p["Retail"].box(s * x, -14, z + 2.8, 5, 0.25, 0.59, "shop")
                if lod == 0:
                    for j in (-1.5, 1.5):
                        p["Counters"].box(
                            s * x + j, -18, 1.15, 0.68, 0.2, 0.45, "frame"
                        )
                        p["Retail"].box(s * x + j, -14, 5.08, 1.9, 0.38, 2.7, "night")
    p["Mezzanine"].box(0, -3.12, 4.67, 7, 17.24, 0.4, "floor")
    for y in (-28.5, 12.5):
        p["Glass"].box(0, y, 0.03, 112, 0.07, 9.62, "glass")
        p["Band"].box(0, y, 4.64, 112, 0.36, 0.52, "band")
        if lod < 2:
            for j in range(-32, 33, 1 if lod == 0 else 4):
                if y < 0 and any(
                    abs(j * 1.75 - x) < 2.96 for x in SPEC["entrance_x_m"]
                ):
                    continue
                p["Mullions"].box(j * 1.75, y, 0, 0.105, 0.17, 9.66, "frame")
            for z in (1, 3.94, 6.02, 8.9):
                p["Mullions"].box(0, y, z, 112, 0.17, 0.09, "frame")
    for x, key in zip(SPEC["entrance_x_m"], ("depart", "main", "arrive"), strict=True):
        p["Signs"].box(x, -28.86, 2.78, 6.2, 0.27, 0.82, "frame", front=key)
        for k in SIDES:
            p["Jambs"].box(x + k * 2.96, -28.82, 0, 0.19, 0.39, 2.79, "frame")
        if lod < 2:
            p["Jambs"].box(x, -28.72, 0, 0.09, 0.17, 2.79, "frame")
            p["Sill"].box(x, -29.44, 0.025, 5, 1.2, 0.06, "band")


def gallery(p, lod):
    if lod == 3:
        return
    g = p["Gallery"]
    g.box(0, 16, 4.39, 112, 6, 0.68)
    if lod < 2:
        for x in (-46, -10.1, 49):
            g.box(x, 12.72, 4.51, 5.24, 0.6, 0.56)
            g.box(x, 12.72, 8.61, 5.24, 0.6, 0.39)
        p["Retail"].box(0, 13.22, 6.8, 102, 0.16, 0.4, "shop")
    g.box(0, 16, 8.61, 112, 6, 0.39)
    portals = SPEC["portal_x_m"]
    cuts = [-56, *[x + d for x in portals for d in (-1.55, 1.55)], 56]
    for left, right in zip(cuts[::2], cuts[1::2], strict=True):
        x = (left + right) / 2
        g.box(x, 19, 5.07, right - left, 0.28, 0.78)
        p["Glass"].box(x, 19, 5.85, right - left, 0.07, 2.76, "glass")
        if lod < 2:
            n = max(1, round((right - left) / (1.35 if lod == 0 else 3)))
            for j in range(1, n):
                p["GalleryFrames"].box(
                    left + j * (right - left) / n, 19, 5.85, 0.09, 0.17, 2.76, "frame"
                )
            p["GalleryFrames"].box(x, 19, 8.12, right - left, 0.16, 0.09, "frame")
    for x in portals:
        p["Portals"].box(x, 19.5, 4.32, 4.55, 1, 0.75)
        for s in SIDES:
            p["Portals"].box(x + s * 1.72, 19, 5.07, 0.34, 0.8, 3.54)
        p["Portals"].box(x, 19, 8.48, 4, 0.85, 0.51, "band")
    for s in SIDES:
        p["Glass"].box(56 * s, 16, 5.07, 0.07, 6, 3.54, "glass")
        for x in range(3, 56, 8 if lod < 2 else 16):
            for y in [13.41, 18.51] if lod < 2 else [18.51]:
                g.box(s * x, y, 0, 0.49, 0.49, 4.4)
                if lod == 0:
                    for k in SIDES:
                        g.beam((s * x, y, 3.58), (s * x + k * 1.07, y, 4.5), 0.31)
            if lod < 2:
                p["Lamps"].box(s * x, 16, 8.5, 2, 0.4, 0.11, "lamp")


def material(folder, prefix, glass):
    mat = bpy.data.materials.new("M_ROMY_Terminal_" + ("Glass" if glass else "Opaque"))
    if mat.node_tree is None:  # Blender 4.x
        mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    for i, (role, slot) in enumerate(
        [
            ("BaseColor", "Base Color"),
            ("Roughness", "Roughness"),
            ("Metallic", "Metallic"),
            ("Normal", "Normal"),
            ("Emissive", "Emission Color"),
        ]
    ):
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.location = (-850, 450 - i * 340)
        tex.image = bpy.data.images.load(
            str(folder / f"{prefix}_{role}.png"), check_existing=True
        )
        if role not in ("BaseColor", "Emissive"):
            tex.image.colorspace_settings.name = "Non-Color"
        output = tex.outputs["Color"]
        if glass and role == "BaseColor":
            tree.links.new(tex.outputs["Alpha"], shader.inputs["Alpha"])
            mat.surface_render_method = "BLENDED"
        if role == "Normal":
            node = tree.nodes.new("ShaderNodeNormalMap")
            node.location = (-500, -500)
            tree.links.new(output, node.inputs["Color"])
            output = node.outputs["Normal"]
        tree.links.new(output, shader.inputs[slot])
    shader.inputs["Emission Strength"].default_value = 1
    return mat


def export(folder, lod):
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
    path = folder / f"gltf/{ASSET}_LOD{lod}.gltf"
    result = bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLTF_SEPARATE",
        use_selection=True,
        export_tangents=True,
        export_animations=False,
    )
    if result != {"FINISHED"}:
        raise RuntimeError(result)
    bpy.ops.object.select_all(action="DESELECT")


def build(folder, prefix):
    from collections import defaultdict

    path = folder / f"{ASSET}.blend"
    if path.exists():
        raise FileExistsError(path)
    (folder / "gltf").mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    opaque, glass = (material(folder / "source", prefix, g) for g in (False, True))

    def collection(name):
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
        return col

    collection("00_Reference")
    collection("90_QA_Helpers")
    for lod in range(4):
        col = collection(f"{lod + 1}0_LOD{lod}")
        parts = defaultdict(Parts)
        for draw in (envelope, roofs, canopy, gallery):
            draw(parts, lod)
        for name, part in parts.items():
            part.link(col, name, glass if name == "Glass" else opaque)
        export(folder, lod)
        col.hide_viewport = col.hide_render = bool(lod)
    for image in bpy.data.images:
        if image.source == "FILE":
            image.filepath = "//source/" + Path(image.filepath).name
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 180
                view.region_3d.view_location = (0, -8, 8)
                view.shading.color_type = "TEXTURE"
    bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=False)


if __name__ == "__main__":
    folder, manifest = sys.argv[sys.argv.index("--") + 1 :]
    build(Path(folder), json.loads(Path(manifest).read_text())["prefix"])
