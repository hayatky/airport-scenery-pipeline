# SPDX-License-Identifier: GPL-3.0-or-later
"""Editable four-level local street furniture. One shared texture atlas."""

import itertools
import math
import random

import bpy
from mathutils import Vector


class Builder:
    def __init__(self, level):
        self.v = []
        self.faces = []
        self.uv = []
        self.level = level
        self.rng = random.Random(118)

    def face(self, indices, tile):
        rect = ((tile % 4) * 256 + 4, tile // 4 * 256 + 4, 248, 248)
        if tile == 8:
            rect = (3, 518, 117, 491)
        if tile == 9:
            rect = (164, 534, 386, 416)
        x, y, w, h = rect
        corners = [(x, y + h), (x + w, y + h), (x + w, y), (x, y)]
        self.faces.append(indices)
        self.uv.extend((u / 1024, 1 - v / 1024) for u, v in corners[: len(indices)])

    def box(self, center, dims, tile, front=None):
        i = len(self.v)
        for z in (-1, 1):
            for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                self.v.append(
                    tuple(
                        a + d * k * 0.5
                        for a, d, k in zip(center, dims, (x, y, z), strict=True)
                    )
                )
        for n, face in enumerate(
            [
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
                (3, 2, 1, 0),
                (4, 5, 6, 7),
            ]
        ):
            self.face([i + j for j in face], front if n == 0 and front else tile)

    def rod(self, start, end, r, tile):
        sides = [8, 6, 5, 4][self.level]
        d = Vector(end) - Vector(start)
        a = d.orthogonal().normalized() * r
        b = d.normalized().cross(a)
        i = len(self.v)
        for point in (start, end):
            for j in range(sides):
                t = math.tau * j / sides
                self.v.append(Vector(point) + a * math.cos(t) + b * math.sin(t))
        for j in range(sides):
            k = (j + 1) % sides
            self.face([i + j, i + k, i + sides + k, i + sides + j], tile)
        for j in range(1, sides - 1):
            self.face([i, i + j + 1, i + j], tile)
            self.face([i + sides, i + sides + j, i + sides + j + 1], tile)

    def crown(self, center, radii, tile, hedge=False):
        # A rounded superellipsoid with a slightly irregular silhouette.
        n = [12, 9, 6, 5][self.level]
        m = [7, 5, 4, 3][self.level]
        if max(radii) < 0.2:
            n, m = 5, 3
        i = len(self.v)
        for row in range(m + 1):
            phi = math.pi * (row / m - 0.5)
            for j in range(n if 0 < row < m else 1):
                t = math.tau * j / n
                ratios = (
                    math.cos(phi) * math.cos(t),
                    math.cos(phi) * math.sin(t),
                    math.sin(phi),
                )
                self.v.append(
                    tuple(
                        a
                        + b
                        * math.copysign(abs(k) ** (0.23 if hedge else 1), k)
                        * self.rng.uniform(
                            0.95 if hedge else 0.76, 1.05 if hedge else 1.23
                        )
                        for a, b, k in zip(center, radii, ratios, strict=True)
                    )
                )
        for j in range(n):
            k = (j + 1) % n
            self.face([i, i + 1 + k, i + 1 + j], tile)
            for row in range(m - 2):
                a = i + 1 + n * row
                self.face([a + j, a + k, a + n + k, a + n + j], tile)
            a = i + 1 + n * (m - 2)
            self.face([a + j, a + k, a + n], tile)

    def build(self, name):
        lod = self.level
        if name == "Hedge":
            self.crown((0, 0, 0.58), (1.48, 0.42, 0.49), 0, True)
            if lod < 4:
                for x in (-0.98, 0, 0.98) if lod < 3 else (0,):
                    self.rod((x, 0, -0.32), (x, 0, 0.59), 0.055, 2)
            for _ in range([74, 19, 4, 0][lod]):
                self.crown(
                    (
                        self.rng.uniform(-1.41, 1.41),
                        self.rng.uniform(-0.38, 0.38),
                        self.rng.uniform(0.82, 1.02),
                    ),
                    (0.16, 0.13, 0.12),
                    self.rng.choice((0, 0, 1)),
                )
        elif name == "Tree":
            self.rod((0, 0, -0.65), (0.09, 0.04, 1.96), 0.125, 2)
            for j in range([8, 7, 5, 3][lod]):
                t = j * 2.4
                top = (math.cos(t) * 1.04, math.sin(t) * 1.04, 2.33 + 0.29 * (j % 4))
                self.rod((0.05, 0, 1.33 + j * 0.077), top, 0.064, 2)
                self.crown(top, (0.45, 0.42, 0.31), j % 2)
                if lod < 2:
                    for k in range(3):
                        tip = (
                            top[0] + 0.56 * math.cos(t + k),
                            top[1] + 0.56 * math.sin(t + k),
                            top[2] + 0.59,
                        )
                        self.rod(top, tip, 0.026, 2)
                        self.crown(tip, (0.34, 0.32, 0.22), k % 2)
        elif name == "Ramp":
            self.box((0, 0, 0), (4, 1.086, 0.24), 6)
            self.v = [
                (x, y, 0.008 + 0.122 * (y + 0.543) / 1.086 if z > 0 else -0.12)
                for x, y, z in self.v
            ]
        elif name == "Lamp":
            self.rod((0, 0, -0.65), (0, 0, 6.65), 0.087, 3)
            self.box((0, 0, 0.15), (0.49, 0.49, 0.58), 6)
            n = [8, 5, 3, 1][lod]
            arm = [
                (
                    0,
                    0.83 * (1 - math.cos(j * math.pi / (2 * n))),
                    6.65 + 0.83 * math.sin(j * math.pi / (2 * n)),
                )
                for j in range(n + 1)
            ]
            for a, b in itertools.pairwise(arm):
                self.rod(a, b, 0.058, 3)
            self.box((0, 1.13, 7.48), (0.42, 0.85, 0.15), 4)
            self.box((0, 1.18, 7.39), (0.37, 0.71, 0.043), 5)
            if lod < 2:
                self.rod((0, 0, 0.36), (0, 0, 1.38), 0.106, 6)
                self.box((0, 0.106, 0.92), (0.11, 0.028, 0.32), 4)
        elif name == "ParkingSign":
            self.box((0, 0, 1.49), (0.76, 0.19, 3.28), 3, 8)
            self.box((0, 0, 0.08), (0.93, 0.39, 0.51), 6)
            self.box((1.12, 0, 1.81), (1.15, 0.1, 1.26), 3, 9)
            self.rod((1.12, 0.06, -0.53), (1.12, 0.06, 1.81), 0.065, 3)
        elif name == "WaveRail":
            for x in (-0.975, 0.975):
                self.rod((x, 0, -0.15), (x, 0, 0.95), 0.031, 6)
            for z in (0.38, 0.91):
                self.rod((-1, 0, z), (1, 0, z), 0.023, 6)
            if lod < 3:
                for sign in (-1, 1):
                    n = [20, 12, 6][lod]
                    points = [
                        (
                            -0.97 + 1.94 * j / n,
                            0,
                            0.645 + 0.247 * sign * math.cos(j * math.tau / n),
                        )
                        for j in range(n + 1)
                    ]
                    for a, b in itertools.pairwise(points):
                        self.rod(a, b, 0.013, 6)
        elif name == "KerbBlock":
            self.box((0, 0, 0.0075), (0.996, 0.22, 0.255), 6)
        else:
            raise ValueError(name)
        mesh = bpy.data.meshes.new(f"{name}_LOD{lod}")
        mesh.from_pydata(self.v, [], self.faces)
        mesh.update()
        layer = mesh.uv_layers.new(name="UVMap")
        for entry, coord in zip(layer.data, self.uv, strict=True):
            entry.uv = coord
        return bpy.data.objects.new(mesh.name, mesh)


def build_kit(root, mat, originals):
    bs = mat.node_tree.nodes.get("Principled BSDF")
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(root / "textures/Street_Emission.png"))
    tex.location = (-850, -550)
    mat.node_tree.links.new(tex.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 4
    for level in range(4):
        for name in (
            "Lamp",
            "Tree",
            "Hedge",
            "ParkingSign",
            "Ramp",
            "WaveRail",
            "KerbBlock",
        ):
            if not level and name in originals:
                continue
            group = bpy.data.collections.new(f"Street_{name}_LOD{level}")
            bpy.context.scene.collection.children.link(group)
            obj = Builder(level).build(name)
            group.objects.link(obj)
            obj.data.materials.append(mat)
            if level == 0:
                obj.select_set(True)
                bpy.context.view_layer.objects.active = obj
                bpy.ops.export_scene.gltf(
                    filepath=str(root / f"{name}.glb"),
                    export_format="GLB",
                    use_selection=True,
                    export_tangents=True,
                )
                obj.select_set(False)
                originals[name] = obj
            obj.hide_render = True
            obj.hide_set(True)
    return originals
