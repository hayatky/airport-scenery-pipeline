# SPDX-License-Identifier: GPL-3.0-or-later
"""Export static material parts directly or a single atlas via XPlane2Blender."""

import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_obj import BOUNDS, validate

work = Path(bpy.data.filepath).parent
asset = Path(bpy.data.filepath).stem
package = work / "xplane12/Custom Scenery" / asset
placement = json.loads((work / "xplane12/placement.json").read_text())


def export_parts():
    """Static scenery only. Each OBJ uses world coordinates in the shared asset frame."""
    parts = placement["parts"]
    buckets = {role: [[] for _ in range(4)] for role in parts}
    for i in range(4):
        name = f"{i + 1}0_LOD{i}"
        col = bpy.data.collections.get(name) or bpy.data.collections[name + ".000"]
        col.hide_viewport = False
        bpy.context.view_layer.update()
        for obj in col.objects:
            mesh = obj.data
            uv = mesh.uv_layers.active.data
            normals = mesh.corner_normals
            transform = obj.matrix_world
            rotation = transform.to_3x3().inverted().transposed()
            for tri in mesh.loop_triangles:
                mat = mesh.materials[tri.material_index]
                role = mat.name.removeprefix(f"M_{asset}_")
                # Blender Z-up to OBJ8 Y-up. OBJ8 faces wind clockwise.
                for i_loop in reversed(tri.loops):
                    x, y, z = (
                        transform @ mesh.vertices[mesh.loops[i_loop].vertex_index].co
                    )
                    nx, ny, nz = (rotation @ normals[i_loop].vector).normalized()
                    buckets[role][i].append((x, z, -y, nx, nz, -ny, *uv[i_loop].uv))
    for role, part in parts.items():
        path = package / part["obj"]
        prefix = part["prefix"]
        table = {}
        indices = []
        draws = []
        expected = []
        for i, corners in enumerate(buckets[role]):
            count = len(corners) // 3
            expected.append((count, count if role == "Glass" else 0))
            if not count:
                continue
            if not draws and i:
                draws.append(f"ATTR_LOD 0 {BOUNDS[i]}")
            draws.extend(
                [
                    f"ATTR_LOD {BOUNDS[i]} {BOUNDS[i + 1]}",
                    f"TRIS {len(indices)} {len(corners)}",
                ]
            )
            for corner in corners:
                indices.append(table.setdefault(corner, len(table)))
        rows = [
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
        rows.extend("VT " + " ".join(f"{n:.8f}" for n in v) for v in table)
        for j in range(0, len(indices), 10):
            chunk = indices[j : j + 10]
            if len(chunk) == 10:
                rows.append("IDX10 " + " ".join(map(str, chunk)))
            else:
                rows.extend(f"IDX {idx}" for idx in chunk)
        data = "\n".join(rows + draws) + "\n"
        print(role, validate(data, path.parent, prefix, expected=expected, part=role))
        path.write_text(data, encoding="ascii")


def export_single():
    from io_xplane2blender.xplane_helpers import logger
    from io_xplane2blender.xplane_types.xplane_file import (
        createFileFromBlenderRootObject,
    )

    obj = package / placement["obj"]
    normal = next(obj.parent.glob("*_NML.png"))
    base = normal.name.removesuffix("_NML.png")
    scene = bpy.context.scene
    scene.xplane.version = "1200"
    root = bpy.data.collections.new(asset)
    scene.collection.children.link(root)
    root.xplane.is_exportable_collection = True
    layer = root.xplane.layer
    layer.name = str(obj)
    layer.export_type = "scenery"
    layer.texture = str(obj.parent / f"{base}.png")
    layer.texture_normal = str(normal)
    layer.texture_lit = str(obj.parent / f"{base}_LIT.png")
    layer.normal_metalness = True
    layer.lods = "4"
    bounds = BOUNDS
    expected = []
    glass_uv = []
    for i in range(4):
        layer.lod[i].near = bounds[i]
        layer.lod[i].far = bounds[i + 1]
        name = f"{i + 1}0_LOD{i}"
        col = bpy.data.collections.get(name) or bpy.data.collections[name + ".000"]
        col.hide_viewport = col.hide_render = False
        total = glass = 0
        for mesh in col.objects:
            root.objects.link(mesh)
            props = mesh.xplane
            props.override_lods = True
            props.lod = tuple(i == j for j in range(4))
            props.override_weight = True
            is_glass = mesh.active_material.name.endswith("_Glass")
            props.weight = 100 if is_glass else 0
            count = len(mesh.data.loop_triangles)
            total += count
            if is_glass:
                glass += count
                glass_uv.extend(
                    tuple(loop.uv) for loop in mesh.data.uv_layers.active.data
                )
        expected.append((total, glass))
    bpy.context.view_layer.update()
    data = createFileFromBlenderRootObject(root, bpy.context.view_layer).write()
    if not data or logger.findErrors():
        raise RuntimeError(logger.findErrors())
    options = {}
    if asset != "ROMY_Smoke":
        # Both atlases reserve a rectangular region for transparent panels.
        u, v = zip(*glass_uv, strict=True)
        epsilon = 0.00001
        options = dict(
            expected=expected,
            glass_region=(
                min(u) - epsilon,
                min(v) - epsilon,
                max(u) + epsilon,
                max(v) + epsilon,
            ),
        )
    print("Validated triangles:", validate(data, obj.parent, base, **options))
    obj.write_text(data, encoding="utf-8")


if "parts" in placement:
    export_parts()
else:
    export_single()
