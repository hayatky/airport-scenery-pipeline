# SPDX-License-Identifier: GPL-3.0-or-later
"""Extend only the MSFS WestYard mesh in a fresh copy of the original Ground."""

import hashlib
import json
import shutil
import sys
from pathlib import Path

import bmesh
import bpy

source = Path(bpy.data.filepath).parent
dest = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
rows = json.loads((source / "layers.json").read_bytes())
name = "WestYard_asphalt"
(row,) = [r for r in rows if r["name"] == name]
mesh = bpy.data.objects[name].data
assert len(rows) == 38 and row["guid"] == "e3f7baed-fc62-5957-9780-74405b14d0df"
assert (
    len(mesh.vertices)
    == len(mesh.polygons)
    == row["triangles"]
    == row["vertices"]
    in (102, 108)
)
assert len(mesh.uv_layers) == len(mesh.materials) == 1
bm = bmesh.new()
bm.from_mesh(mesh)
digest = hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert digest in {
    "3fb929d4240262b7cd3dc856407173a13f3f2839c9ce8a7dc0c890bd0aa634e9",
    "1d95740988b43bb765733d1b59e26c021bb46d12c074dd5db542b01e40db2cda",
}
original_vertices = list(bm.verts)[:102]
original_faces = list(bm.faces)[:102]
added_faces = []
if len(bm.verts) == 108:
    # Only the approved West02 input has the six extension vertices at the end.
    bmesh.ops.delete(bm, geom=list(bm.verts)[102:], context="VERTS")
    assert len(bm.faces) == 102
uv = bm.loops.layers.uv.active
north, south = sorted([v for v in bm.verts if v.co.x == -43], key=lambda v: -v.co.y)
h = north.co.y
assert abs(h - 14.763895) < 1e-5 and south.co.y == -h
# Preserve the existing two seam vertices and the 8 m texture repeat.
v = [north, south]
for x, y in [
    (-24.8, -h),
    (-24.8, 14.9),
    (19.3, 14.9),
    (19.3, 21.4),
    (-28, 21.4),
    (-28, h),
]:
    v.append(bm.verts.new((x, y, 0)))
for indices in [(3, 5, 6), (5, 3, 4), (7, 1, 2), (1, 7, 0), (6, 7, 3), (2, 3, 7)]:
    face = bm.faces.new([v[i] for i in indices])
    added_faces.append(face)
    for loop in face.loops:
        loop[uv].uv = loop.vert.co.xy / 8
vertex_order = {v: i for i, v in enumerate(original_vertices + v[2:])}
face_order = {f: i for i, f in enumerate(original_faces + added_faces)}
bm.verts.sort(key=vertex_order.__getitem__)
bm.faces.sort(key=face_order.__getitem__)
bm.normal_update()
assert all(f.normal.z > 0.999 for f in bm.faces)
bm.to_mesh(mesh)
bm.free()
mesh.update()
assert not mesh.validate() and len(mesh.vertices) == len(mesh.polygons) == 108
row.update(vertices=108, triangles=108)
dest.mkdir(parents=True)
shutil.copytree(source / "textures", dest / "textures")
(dest / "layers.json").write_text(json.dumps(rows, indent=2), encoding="utf8")
for screen in bpy.data.screens:
    for area in screen.areas:
        for space in area.spaces:
            if space.type == "FILE_BROWSER" and space.params:
                space.params.directory = b"_" * 1022
                space.params.directory = b"//"
for im in bpy.data.images:
    path = im.filepath
    assert (
        path.startswith("//textures/")
        and not im.packed_file
        and (dest / path[2:]).is_file()
    )
    im.filepath_raw = "_" * 1022
    im.filepath_raw = path
bpy.context.scene.render.filepath = "//renders/"
bpy.ops.wm.save_as_mainfile(
    filepath=str(dest / "RJSM_Ground.blend"), relative_remap=False, compress=True
)

# Export only the changed layer. Asobo replaces the material from the PNG maps.
payload = dest / "payload"
(payload / "projected").mkdir(parents=True)
(payload / "projected.json").write_text(json.dumps([row], indent=2), encoding="utf8")
bpy.ops.object.select_all(action="DESELECT")
obj = bpy.data.objects[name]
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
bpy.ops.export_scene.gltf(
    filepath=str(payload / "projected" / (name + ".glb")),
    export_format="GLB",
    use_selection=True,
    export_tangents=True,
    export_yup=True,
    export_animations=False,
    export_materials="NONE",
)
