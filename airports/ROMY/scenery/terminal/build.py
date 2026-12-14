# SPDX-License-Identifier: GPL-3.0-or-later
"""Construct editable terminal modules in the reference group frame."""

import json
import sys
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from maps import CELLS, FAR, PAD, SIGNS, SIZE, WALL, font_path  # noqa: E402

ASSET = "ROMY_Terminal"
SPEC = json.loads((HERE / "spec.json").read_text())["design"]
OFFSET = Vector(SPEC["group_world_m"]) - Vector(SPEC["center_world_m"])
SIDES = (-1, 1)


class Parts:
    def __init__(self, lod):
        self.lod = lod
        self.roles = []
        self.points = []
        self.faces = []
        self.uvs = []

    def polygon(self, indices, corners, key, normal):
        u = Vector((0, 0, 1)).cross(normal).normalized()
        if u.length < 0.01:
            u = Vector((1, 0, 0))
        v = normal.cross(u)
        us = [p.dot(u) for p in corners]
        vs = [p.dot(v) for p in corners]
        if self.lod == 3:
            role = "Lod3"
            rect = FAR.get(key, FAR["wall"])
        elif key in WALL:
            role = "Wall"
            row = WALL.index(key) * 256
            rect = (0, row, SIZE, row + 256)
        elif key in ("tile", "glass"):
            role = "Roof" if key == "tile" else "Glass"
            rect = (0, 0, SIZE, SIZE)
        else:
            role = "Trim"
            rect = CELLS[key]
        self.roles.append(role)
        self.faces.append(indices)
        x, y, r, b = rect
        pad = 0 if role == "Roof" else PAD
        sx = (r - x - 2 * pad) / (max(us) - min(us))
        sy = (b - y - 2 * pad) / (max(vs) - min(vs))
        if role == "Wall":
            sx = min(sx, 128)
            sy = min(sy, 128)
        elif role == "Trim" and key not in SIGNS and key not in ("vent", "night"):
            sx = sy = min(sx, sy, 256)
        for a, t in zip(us, vs, strict=True):
            self.uvs.append(
                (
                    (x + pad + (a - min(us)) * sx) / SIZE,
                    1 - (b - pad - (t - min(vs)) * sy) / SIZE,
                )
            )

    def tiles(self, corners, normal):
        # Split convex slopes on the bake period. Use the same projected
        # coordinates across all cells, including clipped hip triangles.
        u = Vector((0, 0, 1)).cross(normal).normalized()
        v = normal.cross(u)
        origin = corners[0]
        uv = [((p - origin).dot(u), (p - origin).dot(v)) for p in corners]

        def clip(poly, axis, limit, direction):
            result = []
            for a, b in pairwise(poly + poly[:1]):
                d = (a[axis] - limit) * direction
                e = (b[axis] - limit) * direction
                if d >= 0:
                    result.append(a)
                if d * e < 0:
                    result.append(
                        tuple(a[k] + (b[k] - a[k]) * d / (d - e) for k in (0, 1))
                    )
            return result

        minx, miny = map(min, zip(*uv, strict=True))
        maxx, maxy = map(max, zip(*uv, strict=True))
        cols = max(1, round((maxx - minx) / 3.952))
        rows = max(1, round((maxy - miny) / 4.4))
        w, h = (maxx - minx) / cols, (maxy - miny) / rows
        vertices = {}
        for i in range(cols):
            x = minx + i * w
            strip = clip(clip(uv, 0, x, 1), 0, x + w, -1)
            for j in range(rows):
                y = miny + j * h
                patch = clip(clip(strip, 1, y, 1), 1, y + h, -1)
                face = []
                coords = []
                for a, b in patch:
                    point = round(a, 4), round(b, 4)
                    if point not in vertices:
                        vertices[point] = len(self.points)
                        self.points.append(origin + a * u + b * v + OFFSET)
                    if vertices[point] not in face:
                        face.append(vertices[point])
                        coords.append(((a - x) / w, (b - y) / h))
                if len(face) >= 3:
                    self.faces.append(face)
                    self.roles.append("Roof")
                    self.uvs.extend(coords)

    def solid(self, points, faces):
        pts = list(map(Vector, points))
        center = sum(pts, Vector()) / len(pts)
        first, uv_start = len(self.faces), len(self.uvs)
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
            if key == "tile" and self.lod < 3:
                self.tiles(corners, normal)
            else:
                self.polygon(tuple(start + i for i in indices), corners, key, normal)

        if self.lod < 3 and any(key == "tile" for _, key in faces):
            self.stitch(start, first, uv_start)

    def stitch(self, start, first, uv_start):
        """Join UV patches within one roof solid, never across separate modules."""
        from collections import Counter

        from mathutils.kdtree import KDTree

        # Both slopes can cut the same hip at different distances. Keep the
        # union of the cuts and interpolate each face's own UVs at those cuts.
        tree = KDTree(len(self.points) - start)
        for i in range(start, len(self.points)):
            tree.insert(self.points[i], i)
        tree.balance()
        tol = 0.00005
        shared = {
            i: min(k for _, k, _ in tree.find_range(self.points[i], tol))
            for i in range(start, len(self.points))
        }
        faces = [[shared[i] for i in f] for f in self.faces[first:]]
        counts = Counter(tuple(sorted(e)) for f in faces for e in pairwise(f + f[:1]))
        border = {i for e, n in counts.items() if n == 1 for i in e}
        uv = self.uvs[uv_start:]
        del self.uvs[uv_start:]
        offset = 0
        roles = self.roles[first:]
        del self.faces[first:], self.roles[first:]
        for face, role in zip(faces, roles, strict=True):
            mapped = []
            result = []
            coords = uv[offset : offset + len(face)]
            offset += len(face)
            for j, (a, b) in enumerate(pairwise(face + face[:1])):
                result.append(a)
                mapped.append(coords[j])
                if counts[tuple(sorted((a, b)))] != 1:
                    continue
                origin = self.points[a]
                line = self.points[b] - origin
                cuts = []
                for k in border - {a, b}:
                    delta = self.points[k] - origin
                    t = delta.dot(line) / line.length_squared
                    if 0 < t < 1 and (delta - t * line).length < tol:
                        cuts.append((t, k))
                for t, k in sorted(cuts):
                    result.append(k)
                    mapped.append(
                        tuple(
                            Vector(coords[j]).lerp(
                                Vector(coords[(j + 1) % len(face)]), t
                            )
                        )
                    )
            if len(result) == len(face):
                self.faces.append(result)
                self.roles.append(role)
                self.uvs.extend(mapped)
                continue
            # The added collinear points can form zero-area ears in Blender's
            # n-gon tessellation. Split just these convex faces about the center.
            center = len(self.points)
            self.points.append(
                sum((self.points[i] for i in face), Vector()) / len(face)
            )
            middle = tuple(
                sum(axis) / len(coords) for axis in zip(*coords, strict=True)
            )
            for j, a in enumerate(result):
                self.faces.append((result[j - 1], a, center))
                self.roles.append(role)
                self.uvs.extend((mapped[j - 1], mapped[j], middle))

    def eaves(self, a, b, outward, slope, count=None):
        """Closed clay covers with a sloping lime rim and a terracotta face."""
        a, b = Vector(a), Vector(b)
        direction = Vector((*outward, 0)).normalized()
        along = (b - a).normalized()
        up = along.cross(direction)
        if up.z < 0:
            up = -up
        axis = direction - Vector((0, 0, slope))
        count = count or max(1, round((b - a).length / 0.247))
        angles = (0, pi / 3, 2 * pi / 3, pi, 1.5 * pi)
        n = len(angles)
        for j in range(count):
            center = a.lerp(b, (j + 0.5) / count)
            points = [
                center + length * axis + r * (cos(angle) * along + sin(angle) * up)
                for length, r in ((-0.12, 0.097), (0.205, 0.101), (0.228, 0.069))
                for angle in angles
            ]
            faces = [(tuple(range(n)), "ridge"), (tuple(range(2 * n, 3 * n)), "ridge")]
            for base, key in ((0, "ridge"), (n, "lime")):
                for i in range(n):
                    k = base + i
                    other = base + (i + 1) % n
                    faces.append(((k, other, other + n, k + n), key))
            self.solid(points, faces)

    def rod(self, a, b, r, key, n=10):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        pts = [
            p + r * (cos(2 * pi * i / n) * u + sin(2 * pi * i / n) * v)
            for p in (a, b)
            for i in range(n)
        ]
        self.solid(
            pts,
            [(tuple(range(n)), key), (tuple(range(n, 2 * n)), key)]
            + [((i, (i + 1) % n, (i + 1) % n + n, i + n), key) for i in range(n)],
        )

    def slab(self, loop, h, key, bottom=None):
        n = len(loop)
        pts = [Vector(p) + Vector((0, 0, k)) for k in (-h, 0) for p in loop]
        self.solid(
            pts,
            [(tuple(range(n)), bottom or key), (tuple(range(n, 2 * n)), key)]
            + [
                (
                    (i, (i + 1) % n, (i + 1) % n + n, i + n),
                    "lime" if key == "tile" else key,
                )
                for i in range(n)
            ],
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

    def bargeboard(self, x, y, z, k, width, key):
        # Vertical mitres meet at the same X at ridge and valley. Square
        # beam ends leave a triangular reveal under each cover tile.
        points = [
            (
                x + k * dx,
                y + side * width / 2,
                z - dx * 2.47 / 4.65 + up * width * 0.565,
            )
            for dx in (0, 4.65)
            for side, up in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        self.solid(
            points,
            [
                (face, key)
                for face in (
                    (0, 1, 2, 3),
                    (4, 5, 6, 7),
                    (0, 1, 5, 4),
                    (1, 2, 6, 5),
                    (2, 3, 7, 6),
                    (3, 0, 4, 7),
                )
            ],
        )

    def beam(self, a, b, width, key="wall"):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        u = axis.cross(Vector((0, 0, 1))).normalized() * width / 2
        if not u.length:
            u = Vector((width / 2, 0, 0))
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
        if self.lod < 3 and (z < 6 or key == "glass"):
            for face in ((1, 2, 5, 4), (2, 0, 3, 5)):
                self.slab(
                    [pts[i] for i in face],
                    0.06 if key == "glass" else 0.26,
                    key,
                    "glass" if key == "glass" else "wood",
                )
            return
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

    def peak(self, loop, top, valley=None):
        n = len(loop)
        points = [*loop, top]
        faces = [((0, i, i + 1), "wall") for i in range(1, n - 1)]
        faces.extend(((i, i + 1, n), "tile") for i in range(n - 1))
        if valley is None:
            faces.append(((n - 1, 0, n), "tile"))
        else:
            # Fold the inner slope up to the skylight instead of spanning
            # the full length with a single low eave.
            points.append(valley)
            faces.extend([((i, n + 1, n), "tile") for i in (0, n - 1)])
            faces.append(((0, n - 1, n + 1), "frame"))
        self.solid(points, faces)

    def link(self, col, name, material):
        label = f"{ASSET}_{name}_{col.name[3:]}"
        mesh = bpy.data.meshes.new(label)
        used = sorted({i for face in self.faces for i in face})
        remap = {old: new for new, old in enumerate(used)}
        mesh.from_pydata(
            [self.points[i] for i in used],
            [],
            [[remap[i] for i in face] for face in self.faces],
        )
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
        roles = list(dict.fromkeys(self.roles))
        for role in roles:
            mesh.materials.append(material[role])
        for poly, role in zip(mesh.polygons, self.roles, strict=True):
            poly.material_index = roles.index(role)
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
            valley = (1.84 * s, -8.74, 19.19) if name == "Crown" else None
            p[name].peak(loop, top, valley)
            if valley and lod < 3:
                for end in (loop[0], loop[-1]):
                    p["Flashing"].beam(end, valley, 0.34, "frame")
                    glass_y = -27.76 if end == loop[0] else 10.32
                    p["Flashing"].beam(
                        (1.82 * s, glass_y, 14.87), (1.82 * s, -8.72, 19.39), 0.21, "al"
                    )
            if lod < 2:
                for a, b in pairwise([*loop, loop[0]]):
                    p["Ridges"].rod(a, top, 0.16, "ridge", 8)
                    lift = Vector((0, 0, 0.145))
                    p["Ridges"].beam(Vector(a) + lift, Vector(top) + lift, 0.18, "lime")
                    if not lod:
                        p["Ridges"].rod(
                            Vector(a) + 1.8 * lift,
                            Vector(top) + 1.8 * lift,
                            0.094,
                            "ridge",
                            8,
                        )
                        if name == "Crown" and b != loop[0]:
                            edge = Vector(b) - Vector(a)
                            outward = Vector((edge.y, -edge.x)) * s
                            p["CrownTiles"].eaves(a, b, outward, 0.45)

                    if not valley or b != loop[0]:
                        p["Fascia"].beam(a, b, 0.34)
                for j in range(3):
                    x, y, z = top
                    p["Finials"].box(
                        x,
                        y,
                        z + 0.2 * j,
                        1.04 - 0.23 * j,
                        1.04 - 0.23 * j,
                        0.21,
                        "lime" if j == 1 else "ridge",
                    )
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
                                "al",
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
    skylight(p, lod)
    if lod < 2:
        for y in (-22.5, 6):
            p["Clerestory"].box(0, y, 10.3, 20, 0.21, 4.44, "night")
    else:
        p["Clerestory"].box(0, -8.25, 10.3, 20, 28.5, 4.44, "night")
    terrace(p, lod)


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
        for i in range(16):
            p["Piers"].box((i - 7.5) * 9.3, -38.2, 0, 0.62, 0.62, 5.14)
    bays = 15
    width = 139.5 / bays
    for i in range(bays):
        x = (i - (bays - 1) / 2) * width
        if lod < 2 and abs(x) < 0.01:
            for side in SIDES:
                p["Canopy"].gable(3.45 * side, -33.9, 5.14, 2.95, 10.6, 1.36)
                p["Piers"].box(2.08 * side, -38.38, 0, 0.62, 0.69, 5.45, "entry")
            p["Glass"].gable(0, -34.05, 5.42, 4.16, 11.5, 2.01, key="glass")
            continue
        p["Canopy"].gable(x, -33.9, 5.14, width, 10.6, 2.47)
        if lod < 2:
            p["Ridges"].rod((x, -39.53, 7.72), (x, -28.5, 7.72), 0.161, "ridge", 10)
            p["Canopy"].box(x, -38.2, 4.56, 9.3, 0.51, 0.58)
            p["Lamps"].box(x, -37.9, 4.48, 2.52, 0.23, 0.08, "lamp")
            if lod == 1:
                continue
            for k in SIDES:
                p["Fascia"].bargeboard(x, -39.23, 7.41, k, 0.29, "iv")
    if lod < 3:
        for i in range(16):
            x = (i - 7.5) * 9.3
            for y in [-38.2, -30.1] if lod < 2 else [-38.2]:
                if abs(abs(x) - 41.85) < 0.1:
                    for shift in (-2.38, 2.38):
                        p["Piers"].box(x + shift, y, 0, 0.45, 0.49, 4.4)
                    p["Piers"].box(x, y, 4.19, 5.23, 0.54, 0.52)
                    continue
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
    p["PorchFloor"].box(0, -33.25, -0.8, 139.5, 9.5, 0.82, "floor")
    for side in SIDES:
        p["RoofDeck"].box(34 * side, -8, 9.94, 50, 41, 0.42)
        p["RoofDeck"].box(0, -8 + side * 17.5, 9.94, 18, 6, 0.42)
    for y in (-28.55, 12.55):
        p["Band"].box(0, y, 9.65, 118.4, 0.42, 0.48, "band")
    for s in SIDES:
        p["EndWalls"].box(57.5 * s, -8, 0, 3, 41, 10)
        p["Mezzanine"].box(32 * s, -8, 4.67, 48, 41, 0.4, "floor")
        stairs(p, lod, s)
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
                for z in (0.04, 5.09) if lod == 0 else (0.04,):
                    if (z < 1 and s < 0) or (z > 1 and x == 6):
                        continue
                    p["Counters"].box(s * x, -18, z, 6, 1, 1, "stone")
                    p["Counters"].box(s * x, -18, z + 1, 6.2, 1.2, 0.12, "frame")
                    p["Retail"].box(s * x, -14, z + 2.8, 5, 0.25, 0.59, "teal")
                    if z < 1:
                        for k in SIDES:
                            p["Retail"].box(
                                s * x + k * 2.2, -14, z, 0.13, 0.19, 2.81, "frame"
                            )
                if lod == 0:
                    for j in (-1.5, 1.5):
                        if s > 0:
                            p["Counters"].box(
                                s * x + j, -18, 1.16, 0.68, 0.2, 0.45, "frame"
                            )
                        if x > 6:
                            p["Retail"].box(
                                s * x + j, -14, 5.09, 1.9, 0.38, 2.81, "night"
                            )
    p["Mezzanine"].box(0, -3.12, 4.67, 7, 17.24, 0.4, "floor")
    for y in (-28.5, 12.5):
        if y < 0:
            p["Glass"].box(0, y, 0.03, 112, 0.07, 9.62, "glass")
        else:
            p["Glass"].box(0, y, 5.07, 112, 0.07, 4.58, "glass")
            p["Service"].box(0, y - 0.28, 0, 112, 0.4, 4.65, "shell")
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
        p["Signs"].box(x, -28.86, 2.78, 4.8, 0.27, 0.67, "frame", front=key)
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
        for x in range(-52, 53, 4):
            if min(abs(x - g) for g in SPEC["portal_x_m"]) < 1.6:
                continue
            p["GalleryRails"].box(x, 19.11, 5.07, 0.085, 0.12, 0.78, "iv")
        for z in (5.19, 5.79, 8.54):
            for left, right in zip(
                [-56, -42.45, 13.05, 54.55], [-45.55, 9.95, 51.45, 56], strict=True
            ):
                p["GalleryRails"].box(
                    (left + right) / 2, 19.15, z, right - left, 0.17, 0.085, "al"
                )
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
                    left + j * (right - left) / n, 19, 5.85, 0.09, 0.17, 2.76, "iv"
                )
            p["GalleryFrames"].box(x, 19, 7.72, right - left, 0.16, 0.09, "iv")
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


def letters(col, mat, lod):
    if not font_path():
        raise FileNotFoundError("Install Hiragino Sans W6, Meiryo or Yu Gothic")
    font = bpy.data.fonts.load(str(font_path()), check_existing=True)
    for name, text, y, z, w, h, d, sign in [
        ("Kanji", "宮 古 空 港", -31.46, 13.11, 14, 1.56, 0.32, 1),
        ("Miyako", "M I Y A K O", 21.27, 12.49, 9.8, 1.02, 0.18, -1),
    ]:
        label = f"{ASSET}_{name}_LOD{lod}"
        curve = bpy.data.curves.new(label, "FONT")
        curve.body = text
        curve.font = font
        curve.extrude = d / 2
        curve.resolution_u = 3 if lod == 0 else 1
        obj = bpy.data.objects.new(label, curve)
        col.objects.link(obj)
        bpy.context.view_layer.update()
        mesh = bpy.data.meshes.new_from_object(
            obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        )
        bpy.data.objects.remove(obj, do_unlink=True)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.0001)
        bmesh.ops.dissolve_degenerate(bm, edges=list(bm.edges), dist=0.0001)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        xs, ys, _ = zip(*(v.co for v in mesh.vertices), strict=True)
        for vertex in mesh.vertices:
            a, b, c = vertex.co
            vertex.co = (
                Vector(
                    (
                        sign * w * ((a - min(xs)) / (max(xs) - min(xs)) - 0.5),
                        y - sign * c,
                        z + h * ((b - min(ys)) / (max(ys) - min(ys)) - 0.5),
                    )
                )
                + OFFSET
            )
        bm = bmesh.new()
        bm.from_mesh(mesh)
        # Windows fonts can yield collinear triangles on the glyph caps.
        # Flip their long diagonals without changing the outline or extrusion.
        bmesh.ops.triangulate(
            bm,
            faces=[
                f
                for f in bm.faces
                if len(f.verts) > 3 and len({v.co.y for v in f.verts}) == 1
            ],
        )

        def flat_cap(face):
            if len(face.verts) != 3:
                return False
            a, b, c = (v.co for v in face.verts)
            return (b - a).cross(c - a).length < 1e-8

        for _ in range(8):
            flat = [f for f in bm.faces if flat_cap(f)]
            if not flat:
                break
            for face in flat:
                if face.is_valid and flat_cap(face):
                    edge = max(face.edges, key=lambda e: e.calc_length())
                    if edge.is_manifold:
                        bmesh.ops.rotate_edges(bm, edges=[edge])
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        uv = mesh.uv_layers.active or mesh.uv_layers.new()
        x, top, _r, _bottom = CELLS["red"]
        for f in mesh.polygons:
            pts = [mesh.vertices[i].co.copy() for i in f.vertices]
            u = max((v - pts[0] for v in pts), key=lambda v: v.length).normalized()
            v = f.normal.cross(u)
            for axis in (u, v):
                if not axis.length:
                    raise ValueError((name, f.index, pts))
            us = [(q - pts[0]).dot(u) for q in pts]
            vs = [(q - pts[0]).dot(v) for q in pts]
            for i, a, b in zip(f.loop_indices, us, vs, strict=True):
                uv.data[i].uv = (
                    (x + 30 + 450 * (a - min(us)) / (max(us) - min(us))) / SIZE,
                    1 - (top + 28 + 200 * (b - min(vs)) / (max(vs) - min(vs))) / SIZE,
                )
        mesh.materials.append(mat)
        col.objects.link(bpy.data.objects.new(label, mesh))


def terrace(p, lod):
    deck = p["Balcony"]
    if lod == 3:
        deck.box(0, -30, 9.55, 26, 5, 1.53)
        deck.box(0, 16, 9, 20.6, 10, 1.4)
        return
    for s in SIDES:
        for loop in [
            [
                (0, -22.05),
                (s * 11.9, -18.84),
                (s * 17.28, -26.17),
                (s * 8.61, -34.9),
                (0, -30.31),
            ],
            [(0, 5), (s * 14, 5), (s * 14, 12), (s * 6.4, 21), (0, 21)],
        ]:
            deck.slab([(*a, 10.36) for a in loop], 0.81, "shell")
            deck.slab([(*a, 10.41) for a in loop], 0.05, "deck")
            for a, b in pairwise(loop[2:]):
                deck.beam((*a, 10.71), (*b, 10.71), 0.92, "shell")
                if lod == 2:
                    continue
                for z, width, key in [
                    (11.21, 0.18, "lime"),
                    (9.5, 0.31, "iv"),
                    (9.28, 0.16, "stone"),
                    (11.79, 0.068, "al"),
                    (11.55, 0.042, "al"),
                ]:
                    deck.beam((*a, z), (*b, z), width, key)
                for i in range(8):
                    u, v = Vector(a).lerp(Vector(b), i / 8)
                    deck.box(u, v, 11.23, 0.068, 0.068, 0.56, "al")
        if lod < 2:
            for x in (1.5, 4.6, 7):
                deck.box(s * x, -31.22, 10.38, 0.13, 0.24, 3.17, "iron")
                deck.beam((s * x, -31.22, 13.46), (s * x, -28.51, 10.41), 0.12, "iron")
            for x in (3.36, 8.59):
                deck.box(s * x, -29.12, 5.11, 0.65, 0.8, 4.6)
                deck.beam((s * x, -29.12, 7.6), (s * x, -31.27, 9.61), 0.45, "iv")
            deck.box(s * 3.34, -30.97, 13.58, 1.38, 1.52, 1.088, "iv")
            deck.box(s * 3.34, -27.94, 14.09, 1.29, 4.72, 0.56, "iv")
    if lod < 2:
        for z in (12.56, 13.46):
            deck.box(0, -31.22, z, 14.14, 0.112, 0.091, "iron")
        for x in range(-5, 6):
            deck.box(x, 21.07, 10.37, 0.063, 0.11, 2.53, "iron")
        deck.box(0, 21.05, 12.32, 10, 0.08, 0.082, "al")


def skylight(p, lod):
    if lod == 3:
        # Two pitched halves share a crest and use the opaque window trim.
        for end in (-27.76, 10.32):
            p["Skylight"].solid(
                [
                    (x, y, z - drop)
                    for y, z in ((end, 15.68), (-8.72, 20.2))
                    for x, drop in ((-1.82, 0.81), (0, 0), (1.82, 0.81))
                ],
                [
                    (f, "night")
                    for f in (
                        (0, 1, 2),
                        (3, 4, 5),
                        (0, 1, 4, 3),
                        (1, 2, 5, 4),
                        (0, 2, 5, 3),
                    )
                ],
            )
        return
    if lod < 2:
        frame = p["Skylight"]
    for s in SIDES:
        for y in (-27.76, 10.32):
            p["Glass"].slab(
                [
                    (0, y, 15.68),
                    (1.82 * s, y, 14.87),
                    (1.82 * s, -8.72, 19.39),
                    (0, -8.72, 20.2),
                ],
                0.045,
                "glass",
            )
            if lod < 2:
                for t in (0, 0.52, 1):
                    frame.beam(
                        (1.82 * s * t, y, 15.68 - 0.81 * t),
                        (1.82 * s * t, -8.72, 20.2 - 0.81 * t),
                        0.115,
                        "al",
                    )
    if lod == 2:
        return
    for i in range(0, 33, 1 if lod == 0 else 4):
        y = -27.76 + i * 1.19
        z = 15.68 + 4.52 * (1 - abs(i / 16 - 1))
        for s in SIDES:
            frame.beam((0, y, z), (1.82 * s, y, z - 0.81), 0.115, "al")
            if i % 2 == 0:
                frame.box(s * 1.82, y, 14.38, 0.11, 0.11, z - 15.19, "iv")
        if i % 2 == 0:
            frame.box(0, y, z - 0.97, 3.64, 0.115, 0.115, "al")
            frame.box(0, y, z - 0.92, 0.08, 0.08, 0.92, "al")


def stairs(p, lod, s):
    x = 61 * s
    stair = p["Stair"]
    stair.gable(x, 4, 8.7, 5, 16, 1.8)
    stair.box(x, 4, 4.67, 4, 15, 0.4)
    for y in (-3.5, 11.5):
        p["Glass"].box(x, y, 0, 4, 0.075, 8.7, "glass")
    p["Glass"].box(63 * s, 4, 0, 0.075, 15, 8.7, "glass")
    if lod == 2:
        return
    for y in (-3.5, 11.5):
        for j in range(-2, 3):
            stair.box(x + j, y, 0, 0.094, 0.14, 8.7, "al")
    for i in range(11):
        stair.box(63 * s, -3.5 + i * 1.5, 0, 0.15, 0.11, 8.7, "al")
    for z in (1.1, 3.7, 5, 6.2, 8.51):
        stair.box(63 * s, 4, z, 0.18, 15, 0.12, "al")
        for y in (-3.5, 11.5):
            stair.box(x, y, z, 4, 0.16, 0.12, "al")
    for u in (x, 65.24 * s):
        count = 30 if lod == 0 else 10
        for i in range(count):
            p["Steps"].box(
                u,
                -3.58 + 9.46 * (i + 0.5) / count,
                0.13 + 4.94 * i / count,
                2.86,
                9.46 / count,
                4.94 / count,
                "cement",
            )
        for k in SIDES:
            for z, w, key in ((1.1, 0.085, "al"), (0.05, 0.26, "cement")):
                stair.beam(
                    (u + k * 1.42, -3.58, z), (u + k * 1.42, 5.88, z + 4.94), w, key
                )
            for i in range(7):
                stair.box(
                    u + k * 1.42,
                    -3.58 + 9.46 * i / 6,
                    0.06 + 4.94 * i / 6,
                    0.06,
                    0.06,
                    1.04,
                    "al",
                )
    p["Steps"].box(61.5 * s, 8.5, 4.67, 11, 5.24, 0.4)


def concourse(p, lod):
    # Open atrium, porcelain floors and lit ceiling rafts behind the curtain wall.
    hall = p["Concourse"]
    for s in SIDES:
        hall.box(28 * s, -19.7, 0.02, 56, 17.5, 0.02, "lobby")
        hall.box(32 * s, -19.7, 5.07, 48, 17.5, 0.02, "lobby")
        hall.box(32 * s, -11.34, 0.04, 48, 0.1, 4.38, "lobby")
        hall.box(32 * s, -11.34, 5.09, 48, 0.1, 4.6, "lobby")
        for z in (4.48, 9.65):
            for y in (-25, -20, -15):
                hall.box(s * 32, y, z, 48, 1.66, 0.3, "iv")
                hall.box(s * 32, y, z - 0.04, 47.8, 0.24, 0.05, "lamp")
        for x in (10.5, 26.5, 43):
            for z in (0.04, 5.09):
                y = -21.8
                key = "toilets" if x == 26.5 else "depart" if s < 0 else "arrive"
                width = 3.2 if key == "toilets" else 5.75
                p["Directions"].box(
                    x * s, y, z + 3.05, width, 0.16, 0.62, "frame", front=key
                )
                for k in SIDES:
                    p["Directions"].box(
                        x * s + k * width * 0.4, y, z + 3.67, 0.047, 0.047, 1.2, "al"
                    )
        for x in range(10, 55, 8):
            for z in (0.04, 5.09):
                seats = p["Seating"]
                seats.box(s * x, -24.7, z + 0.32, 3.64, 0.58, 0.12, "teal")
                seats.box(s * x, -24.43, z + 0.44, 3.64, 0.09, 0.48, "teal")
                for k in SIDES:
                    seats.box(s * x + k * 1.34, -24.7, z, 0.09, 0.49, 0.32, "al")
                if not lod:
                    for t in range(-2, 3):
                        seats.box(
                            s * x + t * 0.72, -24.64, z + 0.44, 0.045, 0.44, 0.17, "al"
                        )
        for x in range(12, 54, 8):
            for z in (0.04, 5.09):
                hall.box(x * s, -11.47, z, 3.8, 0.18, 2.61, "frame", front="night")
                hall.box(x * s, -11.61, z + 2.61, 4.15, 0.38, 0.15, "iv")
                hall.box(x * s, -11.67, z + 2.54, 3.68, 0.16, 0.075, "lamp")
    for x in (-3.4, 3.4):
        hall.box(x, -15.85, 0.04, 0.2, 9.6, 1, "lobby")
        hall.box(x, -21.8, 0.04, 0.32, 0.38, 4.64, "entry")
    hall.box(0, -21.8, 4.05, 7.14, 0.52, 0.62, "entry")
    hall.box(0, -21.8, 3.99, 6.35, 0.28, 0.09, "lamp")
    desks = p["CheckIn"]
    desks.box(-30, -14.4, 3.1, 43, 1.59, 1.36, "iv")
    desks.box(-30, -15.21, 3.2, 43, 0.08, 0.55, "teal")
    for i in range(14):
        x = -49.5 + 3 * i
        desks.box(x, -15, 0.04, 1.78, 0.88, 0.99, "teal" if i < 5 else "wood")
        desks.box(x, -15, 1.03, 1.9, 1.03, 0.08, "lobby")
        desks.box(x + 1.37, -14, 0.04, 0.92, 3, 0.32, "iron")
        desks.box(x, -15.29, 2.42, 1.03, 0.13, 0.64, "frame", front="night")
        desks.box(x, -15.24, 3.06, 0.08, 0.08, 0.2, "al")
    # Broad stair and the two narrow escalators terminate at the mezzanine.
    for x, width in ((-2.06, 2.39), (0.012, 1.39), (1.97, 1.39)):
        stair = p["AtriumStairs"]
        if lod:
            stair.slab(
                [
                    (x + t * width / 2, y, z)
                    for t, y, z in [
                        (-1, -20.68, 0.04),
                        (1, -20.68, 0.04),
                        (1, -11.74, 5.07),
                        (-1, -11.74, 5.07),
                    ]
                ],
                0.15,
                "entry",
            )
        else:
            for j in range(29):
                stair.box(
                    x,
                    -20.68 + (j + 0.5) * 8.94 / 29,
                    0.04,
                    width,
                    8.94 / 29,
                    (j + 1) * 5.03 / 29,
                    "entry",
                )
        for k in SIDES:
            u = x + k * width / 2
            stair.beam((u, -20.68, 0.48), (u, -11.74, 5.51), 0.12, "al")
            for y, z in ((-20.68, 0.04), (-11.74, 5.07)):
                stair.box(u, y, z, 0.08, 0.08, 0.46, "frame")


def curb(p, lod):
    for i in range(-7, 8):
        if not i:
            continue
        x = i * 9.3
        p["Ridges"].box(x, -33.93, 7.46, 0.48, 10.85, 0.19, "lime")
        p["Ridges"].box(x, -33.94, 7.63, 0.37, 10.92, 0.08, "ridge")
        for k in SIDES:
            if lod:
                p["Fascia"].bargeboard(x, -39.22, 7.46, k, 0.24, "lime")
                continue
            p["EaveCaps"].eaves(
                (x, -39.21, 7.61), (x + 4.59 * k, -39.21, 5.18), (0, -1), 0, 17
            )
            p["Crest"].beam(
                (x, -39.48, 7.73), (x + k * 0.44, -39.48, 7.52), 0.138, "ridge"
            )
            for j in range(3):
                p["Crest"].rod(
                    (x + k * (0.205 + j * 0.093), -39.41, 7.68 - j * 0.05),
                    (x + k * (0.205 + j * 0.093), -39.57 - j * 0.014, 7.68 - j * 0.05),
                    0.101 - j * 0.018,
                    "lime",
                    8,
                )
        if not lod:
            for j in range(6):
                a = 2 * pi * j / 6
                u = x + 0.052 * cos(a)
                z = 7.76 + 0.052 * sin(a)
                p["Crest"].rod((u, -39.69, z), (u, -39.72, z), 0.019, "ridge", 6)
    for s in SIDES:
        for k in SIDES:
            x = s * 41.85 + k * 2.825
            p["Drips"].box(x, -52.9, 4.65, 0.17, 29.5, 0.16, "lime")
            if not lod:
                p["WalkTiles"].eaves(
                    (x, -67.65, 4.91), (x, -38.15, 4.91), (k, 0), 1.53 / 2.825
                )
        if not lod:
            p["GalleryTiles"].eaves(
                (10.3 * s, 19.76, 9), (56 * s, 19.76, 9), (0, 1), 1.96 / 3.76
            )
            p["WalkTiles"].eaves(
                (0, -65.2, 3.49), (104 * s, -65.2, 3.49), (0, 1), 1.54 / 2.9
            )
        for y in (-39.52, -37.3, -35.08, -32.86, -30.64, -28.52):
            p["Lantern"].beam((0, y, 7.38), (2.08 * s, y, 5.39), 0.075, "iv")
            p["Lantern"].beam((0, y, 5.34), (1.04 * s, y, 6.31), 0.068, "al")
            p["Lantern"].box(1.04 * s, y, 5.32, 2.08, 0.1, 0.09, "al")
    if lod:
        return
    for i in range(16):
        x = (i - 7.5) * 9.3
        if abs(abs(x) - 41.85) < 0.1:
            continue
        for y in (-38.2, -30.1):
            p["Plinths"].box(x, y, 0, 0.87, 0.87, 0.11, "cement")
            p["Plinths"].box(x, y, 0.45, 0.81, 0.81, 0.065, "iv")
            p["Plinths"].solid(
                [
                    (x + a * w, y + b * w, z)
                    for z, w in ((3.91, 0.3), (4.32, 0.41))
                    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
                ],
                [
                    (f, "shell")
                    for f in (
                        (0, 1, 2, 3),
                        (4, 5, 6, 7),
                        (0, 1, 5, 4),
                        (1, 2, 6, 5),
                        (2, 3, 7, 6),
                        (3, 0, 4, 7),
                    )
                ],
            )
        for k in SIDES:
            u = x + k * 1.22
            p["Bollards"].rod((u, -37.69, 0.02), (u, -37.69, 0.86), 0.091, "al", 8)
            p["Bollards"].rod((u, -37.69, 0.68), (u, -37.69, 0.78), 0.095, "lime", 8)
    for x in (-35.4, 7.2, 47.8):
        kiosk = p["Information"]
        kiosk.box(x, -31.4, 0.02, 1.55, 0.62, 0.17, "cement")
        kiosk.box(x, -31.4, 0.19, 1.37, 0.31, 2.19, "frame", front="iv")
        kiosk.box(x, -31.58, 1.89, 1.29, 0.09, 0.46, "teal", front="info")
        for j, key in enumerate(("depart", "arrive", "toilets")):
            kiosk.box(x, -31.58, 1.47 - j * 0.37, 1.16, 0.08, 0.25, "iv", front=key)


def apron(p, lod):
    for x in range(-9, 10, 3):
        p["Arcade"].box(x, 19.27, 5.07, 0.38, 0.41, 0.88, "stone")
        p["Arcade"].box(x, 19.27, 7.44, 0.37, 0.42, 0.18, "iv")
        if x < 9:
            for j in range(8):
                a, b = j * pi / 8, (j + 1) * pi / 8
                p["Archivolts"].beam(
                    (x + 1.5 - 1.5 * cos(a), 19.32, 7.61 + 0.98 * sin(a)),
                    (x + 1.5 - 1.5 * cos(b), 19.32, 7.61 + 0.98 * sin(b)),
                    0.14,
                    "iv",
                )
    for x in range(-5, 6):
        p["SignSteel"].beam((x, 21.05, 12.82), (x, 19.24, 10.41), 0.071, "iron")
        if x < 5:
            p["SignSteel"].beam((x, 21.02, 11.22), (x + 1, 21.02, 12.76), 0.052, "al")
    for s in SIDES:
        vent = p["VentEast" if s > 0 else "VentWest"]
        for x in (24, 28, 32):
            if x != 24:
                vent.box(s * x, 8.4, 10.36, 3, 2, 1.24, "vent")
            vent.box(s * x, 8.4, 11.6, 3.12, 2.12, 0.12, "al")
            if not lod:
                for j in range(8):
                    vent.box(s * x, 9.46, 10.49 + 0.14 * j, 2.9, 0.14, 0.053, "al")
                for k in SIDES:
                    vent.rod(
                        (s * x + k * 0.74, 8.4, 11.72),
                        (s * x + k * 0.74, 8.4, 11.8),
                        0.57,
                        "iron",
                        12,
                    )
    for i in range(0, 33, 2 if not lod else 4):
        y = -27.76 + i * 1.19
        z = 15.68 + 4.52 * (1 - abs(i / 16 - 1))
        for s in SIDES:
            p["Skylight"].beam((0, y, z - 0.92), (0.94 * s, y, z - 0.42), 0.065, "iv")


def details(p, lod):
    if lod >= 2:
        return
    concourse(p, lod)
    curb(p, lod)
    apron(p, lod)
    for x, key in ((53, "bus"), (12, "taxi"), (-29, "depart")):
        p["Wayfinding"].box(x, -38.59, 3.3, 5.81, 0.18, 0.78, "teal", front=key)
        for k in SIDES:
            p["Wayfinding"].box(x + k * 2.37, -38.59, 4.08, 0.075, 0.075, 0.65, "al")
    for x in (-9, -6, -3, 0, 3, 6, 9):
        p["Arcade"].box(x, 19.16, 5.07, 0.21, 0.32, 3.07, "shell")
        if x == 9:
            continue
        for j in range(8):

            def arc(t, x=x):
                return (
                    x + 1.5 - 1.5 * cos(t * pi / 8),
                    19.16,
                    7.61 + 0.98 * sin(t * pi / 8),
                )

            p["Arcade"].beam(arc(j), arc(j + 1), 0.18, "shell")
    for s in SIDES:
        for x in range(10, 51, 8):
            p["Shutters"].box(x * s, 12.51, 0.03, 5.6, 0.16, 3.22, "vent")
            p["Shutters"].box(x * s, 12.65, 3.32, 5.9, 0.36, 0.16, "al")
        p["RearWall"].box(s * 32, -11, 0.03, 48, 0.2, 9.85, "shell")
        p["RearWall"].box(s * 32, -11.18, 2.9, 48, 0.2, 0.35, "teal")
        for j in range(16 if not lod else 6):
            y = -39.68 + 11.22 * j / (15 if not lod else 5)
            p["Lantern"].beam((0, y, 7.45), (2.08 * s, y, 5.45), 0.104, "al")
        for j in range(5):
            p["Lantern"].box(
                s * 2.08 * j / 4, -34.1, 7.38 - 0.505 * j, 0.124, 11.52, 0.143, "al"
            )
        p["Lantern"].beam((0, -39.75, 7.4), (2.08 * s, -39.75, 5.38), 0.24, "al")
        p["Lantern"].rod(
            (3.45 * s, -39.23, 6.57), (3.45 * s, -39.53, 6.57), 0.18, "lime"
        )
        p["Lantern"].rod(
            (3.45 * s, -39.51, 6.57), (3.45 * s, -39.56, 6.57), 0.115, "ridge"
        )
    p["Lantern"].box(0, -39.75, 5.27, 4.31, 0.28, 0.24, "al")
    for x in range(-52, 53, 4):
        p["Lamps"].box(x, 17.9, 8.32, 2.84, 0.42, 0.09, "lamp")
        p["Lamps"].box(x, -26.1, 4.32, 2.96, 0.36, 0.095, "lamp")
        if not lod:
            p["Lamps"].box(x, 16.5, 4.23, 2.42, 0.39, 0.105, "lamp")
            if abs(x) > 8:
                p["Lamps"].box(x, -16.1, 4.42, 2.42, 0.44, 0.11, "lamp")
    if lod:
        return
    for s in SIDES:
        for x in (17, 24.35, 31.7, 39.05):
            for k in SIDES:
                p["Buttresses"].beam(
                    (x * s, 8.1, 10.42), ((x + k * 3.7) * s, 4.9, 10.42), 0.42, "iv"
                )
            p["Buttresses"].beam(
                (x * s, 6.08, 10.49),
                (x * s, -4.1, 13.1 if x < 28 else 11.72),
                0.49,
                "shell",
            )
        p["Fascia"].box(35.1 * s, -29.48, 10.44, 43.45, 0.34, 0.38, "lime")
        p["Fascia"].box(35.1 * s, -29.55, 10.24, 43.45, 0.19, 0.16, "al")
        for x in range(15, 56, 7):
            p["Fascia"].beam((x * s, -28.55, 8.9), (x * s, -29.42, 10.4), 0.23, "iv")
        for x in range(2, 105, 5):
            for k in SIDES:
                p["WalkFrame"].beam(
                    (s * x, -68.1, 4.7), (s * x, -68.1 + k * 2.64, 3.31), 0.16, "wall"
                )
                p["WalkFrame"].beam(
                    (s * x, -68.1 + k * 2.23, 2.52),
                    (s * x, -68.1 + k * 1.31, 3.32),
                    0.17,
                    "iv",
                )
            p["Lamps"].box(s * x, -68.1, 3.06, 1.46, 0.244, 0.067, "lamp")
        for y in (-62, -54, -43):
            p["Lamps"].box(s * 41.85, y, 4.31, 1.76, 0.31, 0.09, "lamp")
    for x in (53, 12, -29):
        p["Wayfinding"].box(x - 2.6, -38.32, 0.03, 0.094, 0.11, 2.55, "al")
        p["Wayfinding"].box(x - 2.6, -38.43, 1.12, 0.73, 0.16, 1.63, "iv")
        p["Wayfinding"].box(x - 2.6, -38.53, 2.04, 0.61, 0.08, 0.57, "teal")
        for j in range(8):
            p["Wayfinding"].box(
                x - 2.6, -38.52, 1.24 + j * 0.083, 0.52, 0.054, 0.018, "al"
            )
    for i in range(-7, 8):
        if not i:
            continue
        x = i * 9.3
        edge = p["Fascia"]
        for k in SIDES:
            for y, z, w, key in [
                (-39.31, 7.38, 0.31, "lime"),
                (-39.14, 7.16, 0.22, "wall"),
                (-38.9, 6.94, 0.17, "iv"),
            ]:
                edge.bargeboard(x, y, z, k, w, key)
            truss = p["Rafters"]
            for j in range(12):
                y = -38.88 + j * 0.89
                truss.beam((x, y, 7.26), (x + k * 4.58, y, 4.83), 0.14, "iv")
            for u in (1.4, 3.38):
                truss.box(
                    x + k * u, -33.96, 7.015 - u * 0.53, 0.16, 10.23, 0.17, "shell"
                )
            for y in (-38.19, -30.1):
                truss.beam((x, y, 6.39), (x + 4.46 * k, y, 4.74), 0.18, "shell")
            truss.box(x + k * 1.09, -33.98, 4.57, 0.046, 0.046, 1.96, "frame")
        truss.box(x, -38.19, 4.66, 0.14, 0.19, 2.60, "iv")
        p["Lamps"].box(x, -33.98, 4.49, 2.61, 0.44, 0.118, "al")
        p["Lamps"].box(x, -33.98, 4.45, 2.52, 0.38, 0.072, "lamp")
        for r, y, end, key in (
            (0.19, -39.11, -39.63, "lime"),
            (0.144, -39.62, -39.67, "ridge"),
            (0.088, -39.66, -39.69, "lime"),
            (0.052, -39.68, -39.71, "ridge"),
        ):
            edge.rod((x, y, 7.76), (x, end, 7.76), r, key, 12)
    for i in range(16):
        x = -69.75 + 9.3 * i
        p["Gutters"].box(x, -34, 4.95, 0.35, 10.58, 0.21, "al")
        p["Gutters"].box(x, -39.35, 4.76, 0.39, 0.27, 0.36, "iv")
        p["Gutters"].box(x, -39.50, 4.85, 0.27, 0.045, 0.13, "stone")
        if abs(abs(x) - 41.85) < 0.1:
            continue
        for y in (-38.2, -30.1):
            p["Gutters"].box(x + 0.35, y, 0.08, 0.105, 0.105, 4.45, "al")
            for z, w in ((4.06, 0.71), (4.3, 0.81), (4.42, 0.91)):
                p["Piers"].box(x, y, z, w, w, 0.13, "iv")
    for s in SIDES:
        for y in range(-65, -38, 4):
            p["WalkFrame"].box(s * 41.85, y, 4.42, 5, 0.42, 0.42, "shell")
            for k in SIDES:
                p["WalkFrame"].beam(
                    (s * 41.85, y, 6.12), (s * 41.85 + k * 2.57, y, 4.64), 0.15, "iv"
                )
                p["WalkFrame"].beam(
                    (s * 41.85 + k * 2.36, y, 3.47),
                    (s * 41.85 + k * 1.28, y, 4.5),
                    0.19,
                    "iv",
                )
        for x in range(2, 105, 5):
            p["WalkFrame"].box(s * x, -68.1, 3.13, 0.31, 5.12, 0.34, "iv")


def material(folder, prefix, role_name):
    glass = role_name == "Glass"
    mat = bpy.data.materials.new("M_ROMY_Terminal_" + role_name)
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
            node.inputs["Strength"].default_value = 1.18 if role_name == "Roof" else 1
            tree.links.new(output, node.inputs["Color"])
            output = node.outputs["Normal"]
        tree.links.new(output, shader.inputs[slot])
    shader.inputs["Emission Strength"].default_value = 1
    return mat


def export(folder, lod):
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    modifiers = []
    for obj in col.objects:
        obj.select_set(True)
        if any(len(f.vertices) > 4 for f in obj.data.polygons):
            mod = obj.modifiers.new("Export n-gons", "TRIANGULATE")
            mod.min_vertices = 5
            modifiers.append((obj, mod))
    path = folder / f"gltf/{ASSET}_LOD{lod}.gltf"
    result = bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLTF_SEPARATE",
        use_selection=True,
        export_tangents=True,
        export_apply=True,
        export_animations=False,
    )
    for obj, mod in modifiers:
        obj.modifiers.remove(mod)
    doc = json.loads(path.read_text())
    if any(
        "TANGENT" not in p["attributes"] for m in doc["meshes"] for p in m["primitives"]
    ):
        raise ValueError(f"Missing tangents in {path}")
    if result != {"FINISHED"}:
        raise RuntimeError(result)
    bpy.ops.object.select_all(action="DESELECT")


def build(folder, prefixes):
    from collections import defaultdict

    path = folder / f"{ASSET}.blend"
    if path.exists():
        raise FileExistsError(path)
    (folder / "gltf").mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    mats = {k: material(folder / "source", v, k) for k, v in prefixes.items()}

    def collection(name):
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
        return col

    collection("00_Reference")
    collection("90_QA_Helpers")
    for lod in range(4):
        col = collection(f"{lod + 1}0_LOD{lod}")
        parts = defaultdict(lambda lod=lod: Parts(lod))
        for draw in (envelope, roofs, canopy, gallery, details):
            draw(parts, lod)
        for name, part in parts.items():
            part.link(col, name, mats)
        if lod < 2:
            letters(col, mats["Trim"], lod)
        print(
            "Triangles in LOD",
            lod,
            sum(len(o.data.loop_triangles) for o in col.objects),
            flush=True,
        )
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
    build(Path(folder), json.loads(Path(manifest).read_text())["materials"])
