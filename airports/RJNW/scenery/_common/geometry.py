"""Closed architectural parts. Box and drum z denote their base."""

from math import cos, sin, tau

import bmesh
import bpy
from mathutils import Vector

from .fonts import font_path

UP = Vector((0, 0, 1))


def rebuild_glyph(bm, depth):
    """Rebuild caps from the outline when Blender leaves open font meshes."""
    from mathutils.geometry import delaunay_2d_cdt

    # Use the extruded side outlines to triangulate caps with holes.
    edges = [
        e
        for e in bm.edges
        if all(v.co.z > 0 for v in e.verts)
        and any(any(v.co.z < 0 for v in f.verts) for f in e.link_faces)
    ]
    indices = {
        v: i for i, v in enumerate(dict.fromkeys(v for e in edges for v in e.verts))
    }
    points, _, faces, *_ = delaunay_2d_cdt(
        [v.co.xy for v in indices],
        [(indices[e.verts[0]], indices[e.verts[1]]) for e in edges],
        [],
        0,  # Full constrained triangulation, including voids.
        1e-7,
    )
    # Follow the direction of the side faces. TrueType uses nonzero winding:
    # overlapping strokes add ink, while reversed counters subtract it.
    segments = []
    for edge in edges:
        for loop in edge.link_loops:
            if any(v.co.z < 0 for v in loop.face.verts):
                a, b = loop.vert.co, loop.link_loop_next.vert.co
                segments.append((a.x, a.y, b.x, b.y))

    def ink(face):
        x, y = sum((points[i] for i in face), Vector((0, 0))) / len(face)
        return sum(
            1 if by > ay else -1
            for ax, ay, bx, by in segments
            if (ay > y) != (by > y) and ax + (y - ay) * (bx - ax) / (by - ay) > x
        )

    faces = [f for f in faces if ink(f)]
    if not faces:
        raise ValueError("Empty sign outline")
    bm.clear()
    verts = [bm.verts.new((p.x, p.y, -depth / 2)) for p in points]
    for face in faces:
        bm.faces.new([verts[i] for i in face])
    bmesh.ops.delete(
        bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"
    )
    for v in list(bm.verts):
        if not v.is_manifold:
            bmesh.utils.vert_separate(v, [e for e in v.link_edges if e.is_boundary])
    new = bmesh.ops.extrude_face_region(
        bm, geom=list(bm.faces) + list(bm.edges), use_keep_orig=True
    )
    bmesh.ops.translate(
        bm,
        verts=[v for v in new["geom"] if isinstance(v, bmesh.types.BMVert)],
        vec=(0, 0, depth),
    )


class Parts:
    def __init__(self):
        self.points = []
        self.faces = []
        self.keys = []
        self.charts = {}

    def polygon(self, indices, key):
        self.faces.append(tuple(indices))
        self.keys.append(key)

    def solid(self, points, faces):
        start = len(self.points)
        self.points.extend(map(Vector, points))
        for indices, key in faces:
            self.polygon((start + i for i in indices), key)

    def loft(self, rings, key="wall", *, sides=None):
        """Connect matching, cyclic profiles in order. Cap both ends."""
        n = len(rings[0])
        if n < 3 or len(rings) < 2 or any(len(r) != n for r in rings):
            raise ValueError("Need matching rings")
        last = (len(rings) - 1) * n
        faces = [(range(n), key), (range(last, last + n), key)]
        for base in range(0, last, n):
            for i in range(n):
                a, b = base + i, base + (i + 1) % n
                faces.append(((a, b, b + n, a + n), (sides or {}).get(i, key)))
        self.solid([p for ring in rings for p in ring], faces)

    def box(self, x, y, z, w, d, h, key="wall", front=None, back=None):
        if min(w, d, h) <= 0:
            raise ValueError("Boxes need positive thickness")
        self.loft(
            [
                [
                    (x + i * w / 2, y + j * d / 2, t)
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
                ]
                for t in (z, z + h)
            ],
            key,
            sides={0: front or key, 2: back or key},
        )

    def beam(self, a, b, width, key="metal", depth=None):
        axis = (Vector(b) - Vector(a)).normalized()
        if not axis.length or width <= 0 or (depth is not None and depth <= 0):
            raise ValueError("Invalid beam dimensions")
        u = (
            axis.cross(UP).normalized()
            if abs(axis.z) < 0.99999
            else axis.orthogonal().normalized()
        )
        v = axis.cross(u) * (depth or width) / 2
        u *= width / 2
        self.loft(
            [
                [
                    Vector(p) + i * u + j * v
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
                ]
                for p in (a, b)
            ],
            key,
        )

    def cylinder(self, a, b, r, key="metal", n=16):
        axis = (Vector(b) - Vector(a)).normalized()
        if not axis.length or r <= 0 or n < 3:
            raise ValueError("Invalid cylinder")
        u = axis.orthogonal().normalized() * r
        v = axis.cross(u)
        self.loft(
            [
                [
                    Vector(p) + cos(i * tau / n) * u + sin(i * tau / n) * v
                    for i in range(n)
                ]
                for p in (a, b)
            ],
            key,
        )

    def drum(self, x, y, z, r, h, key="metal", n=16):
        self.cylinder((x, y, z), (x, y, z + h), r, key, n)

    def arch_vault(self, x, y, z, length, span, rise, thickness, key="glass", n=24):
        """Circular barrel along X, outer spring line at z. Radial end caps."""
        from math import asin

        if min(length, span, rise, thickness) <= 0 or rise > span / 2 or n < 2:
            raise ValueError("Invalid barrel")
        radius = span**2 / (8 * rise) + rise / 2
        if thickness >= radius:
            raise ValueError("Invalid thickness")
        half = asin(span / (2 * radius))
        rings = []
        for i in range(n + 1):
            angle = (2 * i / n - 1) * half
            rings.append(
                [
                    (
                        x + s * length / 2,
                        y + r * sin(angle),
                        z + rise - radius + r * cos(angle),
                    )
                    for s, r in (
                        (-1, radius),
                        (1, radius),
                        (1, radius - thickness),
                        (-1, radius - thickness),
                    )
                ]
            )
        start = len(self.points)
        first = len(self.faces)
        self.loft(rings, key)
        # Unroll each curved skin as one island, including the crown.
        for side in (0, 2):
            chart = {}
            for i in range(n + 1):
                for j in (0, 1):
                    chart[start + 4 * i + side + j] = (
                        j * length,
                        2 * half * radius * i / n,
                    )
            for i in range(n):
                self.charts[first + 2 + 4 * i + side] = chart

    def extrude_text(
        self,
        text,
        x,
        y,
        z,
        w,
        h,
        depth,
        key="paint",
        *,
        front=True,
        font=None,
        resolution=3,
    ):
        """Center fitted letters on a ±Y facade. Convert to mesh before disposal."""
        if min(w, h, depth) <= 0 or not text.strip():
            raise ValueError("Invalid sign")
        font = bpy.data.fonts.load(str(font or font_path()), check_existing=False)
        curve = bpy.data.curves.new("Sign", "FONT")
        obj = bpy.data.objects.new("Sign", curve)
        bm = bmesh.new()
        try:
            curve.font = font
            curve.body = text
            # Keep native contour directions. Blender reorients overlapping
            # TrueType strokes as holes when filling a 2D curve.
            curve.dimensions = "3D"
            curve.extrude = depth / 2
            curve.resolution_u = resolution
            bpy.context.scene.collection.objects.link(obj)
            bpy.context.view_layer.update()
            evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
            try:
                bm.from_mesh(evaluated.to_mesh())
            finally:
                evaluated.to_mesh_clear()
            bmesh.ops.remove_doubles(
                bm, verts=list(bm.verts), dist=min(0.0001, depth / 10)
            )
            bmesh.ops.dissolve_degenerate(
                bm, edges=list(bm.edges), dist=min(0.0001, depth / 10)
            )
            rebuild_glyph(bm, depth)
            if any(not v.is_manifold for v in bm.verts):
                raise ValueError(f"Non-manifold sign: {text}")
            xs, ys, _ = zip(*(v.co for v in bm.verts), strict=True)
            left, bottom = min(xs), min(ys)
            sx, sy = w / (max(xs) - left), h / (max(ys) - bottom)
            sign = 1 if front else -1
            for v in bm.verts:
                a, b, c = v.co
                v.co = (
                    x + sign * ((a - left) * sx - w / 2),
                    y - sign * c,
                    z + (b - bottom) * sy - h / 2,
                )
            # 4.5 can produce collinear quads. Triangulate before flipping
            # their diagonals and measure small areas in local coordinates.
            caps = [
                f
                for f in bm.faces
                if len(f.verts) > 3 and len({v.co.y for v in f.verts}) == 1
            ]
            bmesh.ops.triangulate(
                bm, faces=caps, quad_method="BEAUTY", ngon_method="BEAUTY"
            )

            def flat_triangle(face):
                a, b, c = (v.co for v in face.verts)
                return (b - a).cross(c - a).length < 2e-8

            for _ in range(8):
                flat = [f for f in bm.faces if len(f.verts) == 3 and flat_triangle(f)]
                if not flat:
                    break
                for f in flat:
                    if f.is_valid and flat_triangle(f):
                        edge = max(f.edges, key=lambda e: e.calc_length())
                        if edge.is_manifold:
                            bmesh.ops.rotate_edges(bm, edges=[edge])
            bm.verts.index_update()
            start = len(self.points)
            first = len(self.faces)
            # Keep all coplanar cap triangles in the same sign-space projection.
            chart = {start + v.index: (v.co.x, v.co.z) for v in bm.verts}
            for i, face in enumerate(bm.faces):
                if len({v.co.y for v in face.verts}) == 1:
                    self.charts[first + i] = chart
            self.solid(
                [v.co.copy() for v in bm.verts],
                [(tuple(v.index for v in f.verts), key) for f in bm.faces],
            )
        finally:
            bm.free()
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.curves.remove(curve)
            bpy.data.fonts.remove(font)


def link_parts(parts, asset, lod, atlas, materials, roles=None):
    """Map part names to material roles, defaulting to Opaque or Glass."""
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    for name, part in parts.items():
        role = (roles or {}).get(name, "Glass" if name == "Glass" else "Opaque")
        layout = atlas[role] if isinstance(atlas, dict) else atlas
        label = f"{asset}_{name}_LOD{lod}"
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(part.points, [], part.faces)
        if mesh.validate():
            raise ValueError(label)
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.normal_update()
            uv = bm.loops.layers.uv.new("UVMap")
            projected = {}
            bm.verts.index_update()
            for index, (face, key) in enumerate(zip(bm.faces, part.keys, strict=True)):
                if face.calc_area() < 1e-8:
                    raise ValueError((label, key, "degenerate face"))
                if index in part.charts:
                    chart = part.charts[index]
                    if id(chart) not in projected:
                        us, vs = zip(*chart.values(), strict=True)
                        projected[id(chart)] = dict(
                            zip(chart, layout.project(key, us, vs), strict=True)
                        )
                    for loop in face.loops:
                        loop[uv].uv = projected[id(chart)][loop.vert.index]
                    continue
                u = UP.cross(face.normal)
                if u.length < 1e-6:
                    u = Vector((1, 0, 0))
                u.normalize()
                v = face.normal.cross(u)
                pts = [loop.vert.co for loop in face.loops]
                coords = layout.project(
                    key, [p.dot(u) for p in pts], [p.dot(v) for p in pts]
                )
                for loop, pair in zip(face.loops, coords, strict=True):
                    loop[uv].uv = pair
            for edge in bm.edges:
                if not edge.is_manifold or not edge.is_contiguous:
                    raise ValueError((label, edge.index, "open or inconsistent edge"))
                a, b = edge.link_loops
                edge.seam = (
                    a[uv].uv != b.link_loop_next[uv].uv
                    or b[uv].uv != a.link_loop_next[uv].uv
                )
                edge.smooth = not edge.seam
            bm.to_mesh(mesh)
        finally:
            bm.free()
        mesh.materials.append(materials[role])
        col.objects.link(bpy.data.objects.new(label, mesh))
