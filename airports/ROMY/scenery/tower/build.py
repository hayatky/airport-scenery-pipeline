# SPDX-License-Identifier: GPL-3.0-or-later
"""Parametric tower. All vertices are authored directly in local metres."""

import json
import sys
from math import cos, pi, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from maps import CELLS, SIZE  # noqa: E402

SPEC = json.loads((HERE / "spec.json").read_text())["design"]
CAB = SPEC["cab"]
N = CAB["segments"]
FIRST = radians(CAB["first_vertex_deg"])
ANGLES = [FIRST + i * tau / N for i in range(N)]
ASSET = "ROMY_Tower"


def radial(a, r, z, offset=0):
    return Vector((r * cos(a) - offset * sin(a), r * sin(a) + offset * cos(a), z))


class Parts:
    """Group editable solids by function. One UV island per panel or cap."""

    def __init__(self):
        self.points = []
        self.faces = []
        self.uvs = []

    def face(self, indices, key, cap=False):

        pts = [self.points[i] for i in indices]
        x, y, r, b = CELLS[key]
        w, h = r - x - 16, b - y - 16
        if cap:
            dx = max(p.x for p in pts) - min(p.x for p in pts)
            dy = max(p.y for p in pts) - min(p.y for p in pts)
            scale = min(w / dx, h / dy, 112)
            coords = [
                (
                    (p.x - min(q.x for q in pts)) * scale,
                    (p.y - min(q.y for q in pts)) * scale,
                )
                for p in pts
            ]
        else:
            a, c, d, e = pts
            width = (c - a).length
            upper = (d - e).length
            height = ((d + e - a - c) * 0.5).length
            if key in {
                "window",
                "night",
                "vent",
                "door",
                "screen",
                "console",
                "distant",
                "wall",
            } or key.startswith(("glass", "far")):
                u = w / max(width, upper)
                v = h
            else:
                u = min(w / max(width, upper), h / height, 128)
                v = height * u
            shift = (upper - width) * u / 2
            coords = [
                (max(shift, 0), 0),
                (max(shift, 0) + width * u, 0),
                (max(-shift, 0) + upper * u, v),
                (max(-shift, 0), v),
            ]
        uv = [((x + 8 + u) / SIZE, 1 - (b - 8 - v) / SIZE) for u, v in coords]
        # Parallel chords split even-sided caps into a strip of planar quads.
        if cap:
            n = len(indices)
            for j in range(n // 2 - 1):
                strip = (j, j + 1, n - 2 - j, n - 1 - j)
                self.faces.append(tuple(indices[k] for k in strip))
                self.uvs.extend(uv[k] for k in strip)
        else:
            self.faces.append(indices)
            self.uvs.extend(uv)

    def loft(self, rings, skins, caps=None):
        n = len(rings[0])
        start = len(self.points)
        for ring in rings:
            self.points.extend(ring)
        for j, skin in enumerate(skins):
            for i in range(n):
                k = start + j * n
                a, b = k + i, k + (i + 1) % n
                self.face(
                    (a, b, b + n, a + n), skin[i] if isinstance(skin, list) else skin
                )
        if caps:
            end = len(self.points)
            self.face(tuple(reversed(range(start, start + n))), caps[0], True)
            self.face(tuple(range(end - n, end)), caps[1], True)

    def lathe(self, profile, skins, caps=None, n=N, x=0, y=0):
        rings = [
            [radial(FIRST + i * tau / n, r, z) + Vector((x, y, 0)) for i in range(n)]
            for z, r in profile
        ]
        self.loft(rings, skins, caps)

    def box(self, x, y, z, w, d, h, key, a=0, front=None, lean=0):
        rings = [
            [
                radial(a, x + i * w / 2 + t * lean, z + t * h, y + j * d / 2)
                for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ]
            for t in (0, 1)
        ]
        self.loft(rings, [[key, front or key, key, key]], (key, key))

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


def shaft(parts, lod):
    w, d, h = SPEC["shaft_xyz_m"]
    bands = SPEC["band_base_z_m"]
    heights = [-0.8, h] if lod == 3 else [-0.8, 0, *bands, h]
    rings = [
        [
            Vector((i * w / 2, j * d / 2, z))
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        for z in heights
    ]
    parts["Shaft"].loft(
        rings,
        [["farBack", "farRight", "farFront", "farLeft"]]
        if lod == 3
        else ["base", *(["wall"] * 5), "ivory"],
        ("base", "ivory"),
    )
    if lod == 3:
        return
    for level, z in enumerate(bands):
        parts["Bands"].box(0, 0, z, 9.3, 10.09, SPEC["band_thickness_m"], "band")
        for s in (-1, 1):
            # Local +X points out of the facade.
            windows = [(pi / 2, 4.9, 2.38 * s, z - 2.53, 1.23, 1.71)]
            if lod < 2:
                windows.append(
                    (s * pi / 2 - pi / 2, 4.5, s * 2.54, z - 2.74, 1.09, 1.79)
                )
                if level >= 2:
                    windows.append(
                        (
                            -pi / 2,
                            4.9,
                            s * 1.96,
                            [10, 13.96, 17.66][level - 2],
                            1.36,
                            1.64,
                        )
                    )
            for a, r, t, b, width, height in windows:
                parts["Windows"].box(
                    r + 0.029,
                    t,
                    b,
                    0.08,
                    width,
                    height,
                    "frame",
                    a,
                    "night" if (level == 2 or (level == 4 and s == 1)) else "window",
                )
                if not lod:
                    for side in (-1, 1):
                        parts["Jambs"].box(
                            r + 0.08,
                            t + side * (width / 2 + 0.045),
                            b,
                            0.19,
                            0.105,
                            height,
                            "band",
                            a,
                        )
                    for dz in (-0.105, height):
                        parts["Sills"].box(
                            r + 0.135, t, b + dz, 0.34, width + 0.32, 0.11, "ivory", a
                        )
                    parts["Jambs"].box(r + 0.08, t, b, 0.06, 0.046, height, "rail", a)
            if lod < 2:
                angle = 0 if s == 1 else pi
                bottom = max(z - 3.93, (bands[level - 1] + 0.24) if level else 0.08)
                parts["Service"].box(
                    4.58,
                    -s * 2.07,
                    bottom,
                    0.34,
                    1.29,
                    z - bottom,
                    "ivory",
                    angle,
                    "vent",
                )
    if lod < 2:
        parts["Entry"].box(4.94, 0, 0, 0.12, 1.56, 2.42, "frame", -pi / 2, "door")
        parts["Entry"].box(0, -5.29, 2.53, 2.15, 1, 0.14, "band")
        for s in (-1, 1):
            parts["Drain"].lathe(
                [(0.07, 0.12), (20.34, 0.12)],
                ["rail"],
                ("rail", "rail"),
                8,
                4.04 * s,
                4.99,
            )
            parts["Drain"].box(s * 4.241, 5.03, 0.03, 0.46, 0.59, 1.08, "base")
            parts["Drain"].box(s * 3.52, -5.04, 8.149, 0.368, 0.424, 12.41, "ivory")
            if not lod:
                for j in range(17):
                    for y in (-3.45, 4.44):
                        parts["Clips"].box(
                            s * 4.506, y, 1.06 + j * 1.175, 0.091, 0.49, 0.067, "band"
                        )


def gallery(parts, lod):
    z, r = CAB["deck_z_radius_m"]
    low, rb = CAB["bottom_z_radius_m"]
    high, rt = CAB["top_z_radius_m"]
    roof = SPEC["roof_top_z_m"]
    if lod == 3:
        parts["Envelope"].lathe(
            [(19.9, 5.5), (z, 7.13), (low, rb), (high, rt), (roof, 5.1)],
            ["ivory", "band", "distant", "roof"],
            ("ivory", "fascia"),
        )
        return
    parts["Gallery"].lathe(
        [
            (19.81, 5.49),
            (21.18, 7.11),
            (z, 7.13),
            (z, 5.26),
            (22.75, 5.46),
            (low, 5.59),
            (low, 5.31),
            (CAB["floor_top_z_m"], 5.31),
        ],
        ["ivory", "fascia", "roof", "ivory", "frame", "frame", "frame"],
        ("ivory", "cab_floor"),
    )
    parts["Glass"].lathe([(low, rb), (high, rt)], [[f"glass{i}" for i in range(N)]])
    parts["Roof"].lathe(
        [(high, 6.54), (26.45, 6.56), (27.37, 5.11), (roof, 5.1)],
        ["frame", "roof", "fascia"],
        ("ivory", "fascia"),
    )
    for i, a in enumerate(ANGLES):
        parts["Mullions"].box(
            rb, 0, low, 0.23, 0.24, high - low, f"post{i}", a, lean=rt - rb
        )
        if lod == 2:
            continue
        mid = a + pi / N

        def chord(rad, z0, width, height, key, part, angle=mid):
            parts[part].box(
                rad * cos(pi / N),
                0,
                z0,
                width,
                2 * rad * sin(pi / N),
                height,
                key,
                angle,
            )

        chord(
            rb + 0.75 * (rt - rb),
            low + 0.75 * (high - low),
            0.09,
            0.088,
            "frame",
            "Transom",
        )
        chord(rt, high - 0.13, 0.24, 0.26, "frame", "Transom")
        chord(r, z, 0.12, 0.19, "band", "Parapet")
        for dz in [0.38, 0.69, 1.03] if not lod else [1.03]:
            chord(r, z + dz, 0.061, 0.059, "rail", "Railing")
        for j in range(3 if not lod else 1):
            parts["Stanchions"].box(
                r * cos(pi / N),
                r * sin(pi / N) * (2 * j / 3 - 1),
                z,
                0.072,
                0.072,
                1.05,
                "rail",
                mid,
            )
        parts["Braces"].box(4.55, 0, 19.17, 0.299, 0.32, 2.11, "ivory", a, lean=2.38)
        if i % 3 == 0:
            parts["Lights"].box(r, 0, z, 0.094, 0.094, 5.66, "rail", a)
            parts["Lights"].box(r, 0, 27.29, 0.18, 0.18, 0.18, "red", a)


def cabin(parts, lod):
    if lod >= 2:
        return
    floor = CAB["floor_top_z_m"]
    parts["Ceiling"].lathe(
        [(25.994, 5.41), (26.17, 5.41)], ["ivory"], ("cab_ceiling", "ivory")
    )
    for i in range(CAB["console_count"]):
        a = i * tau / CAB["console_count"]
        desk = parts["Consoles"]
        desk.box(4.24, 0, floor, 1.08, 2.35, 0.76, "frame", a, "console")
        desk.box(4.53, 0, 23.79, 0.12, 1.37, 0.7, "seat", a)
        if lod:
            continue
        desk.box(4.22, 0, 23.71, 1.23, 2.55, 0.078, "fascia", a)
        desk.box(-4.46, 0, 23.83, 0.05, 1.27, 0.61, "frame", a + pi, "screen")
        desk.box(4.596, 0, 24.28, 0.022, 0.19, 0.045, "lamp", a)
        desk.box(4.04, 0, 23.8, 0.28, 0.63, 0.05, "seat", a)
        chair = parts["Chairs"]
        chair.box(3, 0, floor, 0.11, 0.11, 0.41, "rail", a)
        chair.box(3, 0, 23.36, 0.56, 0.58, 0.13, "seat", a)
        chair.box(2.73, 0, 23.49, 0.13, 0.58, 0.68, "seat", a, lean=-0.08)
        for s in (-1, 1):
            chair.box(3.02, 0.31 * s, 23.54, 0.37, 0.07, 0.06, "frame", a)
            chair.box(3, 0.31 * s, 23.42, 0.065, 0.07, 0.13, "rail", a)
        parts["Lamps"].box(3.8, 0, 25.94, 0.28, 1.48, 0.059, "lamp", a)


def instruments(parts, lod):
    z = SPEC["roof_top_z_m"]
    top = SPEC["central_mast_top_z_m"]
    if lod == 3:
        parts["Mast"].box(0, 0, z, 0.34, 0.34, top - z, "frame")
        return
    parts["Mast"].lathe(
        [(z, 0.53), (27.98, 0.53), (27.98, 0.17), (31.31, 0.17), (top, 0.133)],
        ["equipment", "fascia", "rail", "red"],
        ("base", "red"),
        8,
    )
    if lod == 2:
        return
    for i, height in enumerate(
        [2.31, 3.74, 2.05, 1.24, 3.57, 2.91, 1.83, 3.14, 2.71, 1.93]
    ):
        a = i * tau / 10
        parts["Aerials"].box(3.99, 0, z, 0.124, 0.124, height, "rail", a)
        if not lod:
            parts["Aerials"].box(3.99, 0, z, 0.29, 0.29, 0.21, "frame", a)
    for s, key in [(-1, "RadarWest"), (1, "RadarEast")]:
        profile = [
            (z, 0.27),
            (27.69, 0.45),
            (28.07, 0.54),
            (28.48, 0.43),
            (28.68, 0.16),
        ]
        parts[key].lathe(
            profile,
            ["equipment"] * 4,
            ("equipment", "equipment"),
            12 if not lod else 6,
            s * 1.94,
        )
    if not lod:
        wind = parts["Anemometer"]
        wind.box(0, -2, z, 0.09, 0.09, 1.9, "rail")
        for i in range(3):
            a = tau * i / 3
            p = radial(a, 0.38, 0)
            wind.box(0.2 - 2 * sin(a), -2 * cos(a), 29.39, 0.4, 0.033, 0.04, "frame", a)
            wind.lathe(
                [(29.32, 0.076), (29.48, 0.11)],
                ["frame"],
                ("frame", "frame"),
                6,
                p.x,
                p.y - 2,
            )
        wind.box(0, -2, 29.21, 0.88, 0.05, 0.065, "frame")
        wind.box(-0.32, -2, 29.13, 0.26, 0.035, 0.21, "red")


def material(folder, prefix, glass):
    mat = bpy.data.materials.new("M_ROMY_Tower_" + ("Glass" if glass else "Opaque"))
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
        for draw in (shaft, gallery, cabin, instruments):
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
                view.region_3d.view_distance = 47
                view.region_3d.view_location = (0, 0, 15)
                view.shading.color_type = "TEXTURE"
    bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=False)


if __name__ == "__main__":
    folder, manifest = sys.argv[sys.argv.index("--") + 1 :]
    build(Path(folder), json.loads(Path(manifest).read_text())["prefix"])
