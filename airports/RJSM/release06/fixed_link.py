# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the static exterior around the native RJSM link. Blender 4.5.17."""

import ast
from collections import defaultdict
from itertools import pairwise
from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def remove_link():
    for obj in list(bpy.data.objects):
        if obj.name.startswith("RJSM_Terminal_MSFixed"):
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.meshes.remove(mesh)
    if "MSFS_comparison" in bpy.context.scene:
        del bpy.context.scene["MSFS_comparison"]


airport = Path(__file__).resolve().parents[1]
source = airport / "scenery/terminal/build.py"
tree = ast.parse(source.read_text(encoding="utf-8"))
tree.body = [
    f
    for f in tree.body
    if isinstance(f, ast.FunctionDef)
    and f.name in ("box", "trim_uv", "finish", "sidewalk")
]
# On the far sidewalk merge only the two 30 cm tactile strips into the adjacent bays.
for f in tree.body:
    if f.name == "sidewalk":
        first = f.body[0]
        if not isinstance(first, ast.Assign) or ast.unparse(first.targets[0]) != "xs":
            raise ValueError("Unexpected sidewalk grid")
        first.value = ast.parse("[-33,-17.85,-15.45,15.45,17.85,33]", mode="eval").body
namespace = dict(
    radians=radians, pairwise=pairwise, Matrix=Matrix, Vector=Vector, bpy=bpy
)
exec(compile(tree, str(source), "exec"), namespace)
box, sidewalk, finish = [namespace[k] for k in ("box", "sidewalk", "finish")]
groups = defaultdict(lambda: ([], [], []))
mats = [bpy.data.materials["M_RJSM_Terminal_Trim"]]


def center(y):
    return 21.50 - (y - 15) * 0.61 / 31.93


def shell(level):
    verts, faces, cells = groups["MSFixedShell"]
    cuts = [14.95, 45.1, 46.38]
    if level < 3:
        cuts = [
            15.055,
            *[15.055 + 29.785 * i / 10 for i in range(1, 10)],
            45.10,
            45.42,
            46.38,
        ]
    for j, y in enumerate(cuts):
        w, lo, hi = (
            (1.80, 3.82, 7.91)
            if y <= 45.10
            else ((1.67, 3.95, 7.72) if y < 46 else (1.30, 4.22, 7.33))
        )
        for t in (0, 0.063):
            for u, z in [
                (-w + t, lo + t),
                (w - t, lo + t),
                (w - t, hi - t),
                (-w + t, hi - t),
            ]:
                verts.append(Vector((center(y) + u, y, z)))
        k = 8 * j
        for i in range(4):
            a, b = k + i, k + (i + 1) % 4
            if j:
                faces.extend([(a - 8, a, b, b - 8), (a - 4, b - 4, b + 4, a + 4)])
                cells.extend([(3, 0, 2, 0)[i], 3])
            if j in (0, len(cuts) - 1):
                cap = (a, b, b + 4, a + 4)
                faces.append(cap if not j else cap[::-1])
                cells.append(1)


def trim(level):
    def panel(name, tile, u, y, z, w, d, h):
        box("MSFixed" + name, tile, center(y) + u, y, z, w, d, h)
        for p in groups["MSFixed" + name][0][-8:]:
            p.x += center(p.y) - center(y)

    for side in (-1, 1):
        for z in (3.902, 7.82):
            panel("Rail", 2, side * 1.82, 29.975, z, 0.084, 29.62, 0.175)
        for y in (15.32, 24.82, 34.72, 44.64):
            panel("Band", 2, side * 1.836, y, 5.846, 0.124, 0.157, 3.77)
        if level < 2:
            for j in range(1, 59):
                y = 15.32 + j * 0.496
                if min(abs(y - a) for a in (24.82, 34.72, 44.64)) < 0.19:
                    continue
                panel("Rib", 2, side * 1.81, y, 5.846, 0.055, 0.059, 3.796)
            panel("Drip", 1, side * 1.843, 29.963, 7.71, 0.05, 29.564, 0.045)
    if level < 2:
        for j in range(1, 30):
            panel("RoofSeam", 2, 0, 15.12 + j * 0.998, 7.92, 3.53, 0.068, 0.044)
    if level == 0:
        for j in range(1, 15):
            y = 15.19 + 1.97 * j
            if y > 21.6:
                panel("Underside", 3, 0, y, 3.798, 3.49, 0.095, 0.062)
        for y in (15.38, 24.82, 34.72, 44.64):
            panel("Cap", 2, 0, y, 7.927, 3.72, 0.15, 0.067)


def generate():
    remove_link()
    for active_lod in range(4):
        namespace.update(groups=groups, mats=mats, active_lod=active_lod)
        shell(active_lod)
        if active_lod < 3:
            trim(active_lod)
        else:
            obj = bpy.data.objects["RJSM_Terminal_Walk_LOD3"]
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.meshes.remove(mesh)
            sidewalk(3)
        finish(active_lod)
