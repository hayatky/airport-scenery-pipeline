# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared closed solids and standard glTF export for the two Phase 3C assets."""

import json
import sys
from math import cos, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

from .atlas import CELLS, PAD, SIZE, STRETCH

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
        self.points.extend(pts)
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
            if key not in STRETCH:
                sx = sy = min(sx, sy, 64)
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

    def drum(self, x, y, z, r, h, key, n=12, wheel=False):
        points = []
        for level in (0, h):
            for i in range(n):
                u, v = r * cos(tau * i / n), r * sin(tau * i / n)
                points.append(
                    (x + level, y + u, z + v) if wheel else (x + u, y + v, z + level)
                )
        faces = [((i, (i + 1) % n, (i + 1) % n + n, i + n), key) for i in range(n)]
        faces.extend((tuple(range(k, k + n)), key) for k in (0, n))
        self.solid(points, faces)

    def link(self, col, name, material, asset):
        label = f"{asset}_{name}_{col.name[3:]}"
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


def material(folder, prefix, glass, asset):
    mat = bpy.data.materials.new(f"M_{asset}_" + ("Glass" if glass else "Opaque"))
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


def export(folder, lod, asset):
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
    path = folder / f"gltf/{asset}_LOD{lod}.gltf"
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


def build(here, draw):
    folder = Path(sys.argv[sys.argv.index("--") + 1])
    config = json.loads((here / "manifest.json").read_text())
    asset, prefix = config["asset"], config["prefix"]
    from collections import defaultdict

    path = folder / f"{asset}.blend"
    if path.exists():
        raise FileExistsError(path)
    (folder / "gltf").mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    opaque, glass = (
        material(folder / "source", prefix, g, asset) for g in (False, True)
    )

    def collection(name):
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
        return col

    collection("00_Reference")
    collection("90_QA_Helpers")
    for lod in range(4):
        col = collection(f"{lod + 1}0_LOD{lod}")
        parts = defaultdict(Parts)
        draw(parts, lod)
        for name, part in parts.items():
            part.link(col, name, glass if name.endswith("Glass") else opaque, asset)
        export(folder, lod, asset)
        col.hide_viewport = col.hide_render = bool(lod)
    for image in bpy.data.images:
        if image.source == "FILE":
            image.filepath = "//source/" + Path(image.filepath).name
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 46
                view.region_3d.view_location = (
                    0,
                    18 if asset.endswith("Jetway") else 0,
                    4,
                )
                view.shading.color_type = "TEXTURE"
    bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=False)
