# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract frozen F furniture from projection.blend without saving the scene."""

import json
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from targets.xplane12.check_obj import BOUNDS, validate

out = Path(sys.argv[-1])
folder = out / "xp/Custom Scenery/RJSM_Landside_F02/objects"
# Keep only the parking-side part of each crossing. Work on temporary imports.
projected = out / "projected.json"
planes = json.loads(projected.read_text())
changed = 0
for plane in planes:
    if plane["layer"] not in ("CrossDeparture", "CrossArrival") or plane[
        "material"
    ] not in ("guide", "tactile"):
        continue
    path = out / "projected" / (plane["name"] + ".glb")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.gltf(filepath=str(path))
    (obj,) = bpy.context.selected_objects
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    if any(
        min(v.co.y for v in face.verts) < -25 < max(v.co.y for v in face.verts)
        for face in bm.faces
    ):
        raise ValueError("Unexpected crossing topology")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -25], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        use_selection=True,
        export_tangents=True,
        export_animations=False,
    )
    from airports.RJSM.scenery.ground.verify import check_model

    plane["triangles"], plane["vertices"] = check_model(
        path, len(obj.data.loop_triangles)
    )
    bpy.data.objects.remove(obj, do_unlink=True)
    changed += 1
if changed != 4:
    raise ValueError("Expected four terminal-side strips")
projected.write_text(json.dumps(planes, indent=2))
rows = []
for name in sorted(
    {p["asset"] for p in json.loads((out / "furniture.json").read_text())}
):
    prefix = {"WaveRail": "white", "KerbBlock": "curb"}.get(name, "Street")
    table = {}
    indices = []
    draws = []
    counts = []
    for lod in range(4):
        key = f"{name}_LOD{lod}"
        obj = bpy.data.objects.get(key) or bpy.data.objects[name]
        if obj.name != key and (lod or name not in ("WaveRail", "KerbBlock")):
            raise ValueError(key)
        obj.hide_set(False)
        obj.hide_render = False
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.context.view_layer.update()
        if not obj.matrix_world.is_identity or obj.modifiers:
            raise ValueError(obj.name)
        mesh = obj.data
        material = mesh.materials[0].name.removeprefix("RJSM_")
        dest = out / "projected" / f"{key}.glb"
        bpy.ops.export_scene.gltf(
            filepath=str(dest),
            export_format="GLB",
            use_selection=True,
            export_tangents=True,
            export_animations=False,
        )
        count = len(mesh.loop_triangles)
        counts.append((count, 0))
        rows.append(
            dict(
                name=key,
                asset="RJSM_F02_" + name,
                material=material,
                lod=lod,
                triangles=count,
            )
        )
        draws.extend(
            [
                f"ATTR_LOD {BOUNDS[lod]} {BOUNDS[lod + 1]}",
                f"TRIS {len(indices)} {3 * count}",
            ]
        )
        normals = mesh.corner_normals
        for tri in mesh.loop_triangles:
            if prefix != "Street":
                # Orthonormal face axes keep a one-metre repeat at every LOD.
                normal = tri.normal
                axis = Vector((1, 0, 0)) if abs(normal.x) < 0.9 else Vector((0, 1, 0))
                vertical = normal.cross(axis).normalized()
                horizontal = vertical.cross(normal).normalized()
            for k in reversed(tri.loops):
                x, y, z = mesh.vertices[mesh.loops[k].vertex_index].co
                nx, ny, nz = normals[k].vector
                if prefix == "Street":
                    u, v = mesh.uv_layers.active.data[k].uv
                else:
                    co = mesh.vertices[mesh.loops[k].vertex_index].co
                    u, v = 0.5 + co.dot(horizontal), 0.5 + co.dot(vertical)
                vertex = (x, z, -y, nx, nz, -ny, u, v)
                indices.append(table.setdefault(vertex, len(table)))
    lines = [
        "I",
        "800",
        "OBJ",
        f"TEXTURE {prefix}.png",
        f"TEXTURE_NORMAL {prefix}_NML.png",
        f"TEXTURE_LIT {prefix}_LIT.png",
        "NORMAL_METALNESS",
        "GLOBAL_specular 1.0",
        f"POINT_COUNTS {len(table)} 0 0 {len(indices)}",
    ]
    lines.extend("VT " + " ".join(f"{x:.8f}" for x in v) for v in table)
    lines.extend(f"IDX {i}" for i in indices)
    text = "\n".join(lines + draws) + "\n"
    validate(text, folder, prefix, expected=counts, part=name)
    # Shorter transition distances for street furniture than terminal buildings.
    bounds = [0, 45, 110, 260, 800]
    for i in range(4):
        text = text.replace(
            draws[i * 2] + "\n", f"ATTR_LOD {bounds[i]} {bounds[i + 1]}\n"
        )
    (folder / f"{name}.obj").write_text(text, encoding="ascii")
(out / "street.json").write_text(json.dumps(rows, indent=2))
