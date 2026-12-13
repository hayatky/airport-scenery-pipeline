# SPDX-License-Identifier: GPL-3.0-or-later
"""Inspect a Blender file against docs/ASSET_SPEC.md quality gates.

Run inside Blender background mode:
    blender -b --factory-startup path/to/asset.blend --python-exit-code 1 \
        --python tools/inspect_asset.py -- --profile tower --collection 10_LOD0
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import asset_rules  # noqa: E402


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile",
        default="tower",
        choices=sorted(asset_rules.PROFILES),
        help="Quality gate profile from tools/asset_rules.py.",
    )
    parser.add_argument(
        "--collection",
        action="append",
        default=[],
        help="Collection name or prefix to inspect (repeatable). Defaults to all mesh objects.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional path to write the JSON QA report.",
    )
    parser.add_argument(
        "--report-only",
        action="store_true",
        help="Exit 0 even when quality gates fail (useful for auditing reference models).",
    )
    return parser.parse_args(argv)


def _select_mesh_objects(bpy_mod: Any, collection_filters: list[str]) -> list[Any]:
    if not collection_filters:
        return [obj for obj in bpy_mod.context.scene.objects if obj.type == "MESH"]

    matched: dict[str, Any] = {}
    for col in bpy_mod.data.collections:
        if any(col.name == f or col.name.startswith(f) for f in collection_filters):
            for obj in col.all_objects:
                if obj.type == "MESH":
                    matched[obj.name] = obj
    return [matched[name] for name in sorted(matched)]


def collect_blender_metrics(collection_filters: list[str]) -> dict[str, Any]:
    import bmesh
    import bpy
    from mathutils import Vector

    depsgraph = bpy.context.evaluated_depsgraph_get()
    objects = _select_mesh_objects(bpy, collection_filters)

    unique_meshes: set[str] = set()
    meshes_without_uv: set[str] = set()
    uv_out_of_bounds_meshes: set[str] = set()
    unapplied_scale_objects: list[str] = []
    unapplied_rotation_objects: list[str] = []
    materials_used: dict[str, Any] = {}
    evaluated_triangles = 0
    non_manifold_edges = 0
    zero_area_faces = 0

    min_co = [math.inf, math.inf, math.inf]
    max_co = [-math.inf, -math.inf, -math.inf]

    for obj in objects:
        mesh_data = obj.data
        unique_meshes.add(mesh_data.name)

        if any(abs(s - 1.0) > 1e-4 for s in obj.scale):
            unapplied_scale_objects.append(obj.name)
        if any(abs(r) > 1e-4 for r in obj.rotation_euler):
            unapplied_rotation_objects.append(obj.name)

        for mat in mesh_data.materials:
            if mat is not None:
                materials_used[mat.name] = mat

        if not mesh_data.uv_layers:
            meshes_without_uv.add(mesh_data.name)
        else:
            uv_layer = mesh_data.uv_layers.active or mesh_data.uv_layers[0]
            for loop in uv_layer.data:
                u, v = loop.uv.x, loop.uv.y
                if u < -1e-4 or u > 1.0 + 1e-4 or v < -1e-4 or v > 1.0 + 1e-4:
                    uv_out_of_bounds_meshes.add(mesh_data.name)
                    break

        eval_obj = obj.evaluated_get(depsgraph)
        eval_mesh = eval_obj.to_mesh()
        try:
            eval_mesh.calc_loop_triangles()
            evaluated_triangles += len(eval_mesh.loop_triangles)

            bm = bmesh.new()
            try:
                bm.from_mesh(eval_mesh)
                non_manifold_edges += sum(
                    1 for edge in bm.edges if not edge.is_manifold
                )
                zero_area_faces += sum(
                    1 for face in bm.faces if face.calc_area() < 1e-8
                )
            finally:
                bm.free()

            matrix = eval_obj.matrix_world
            for vert in eval_mesh.vertices:
                world_co: Vector = matrix @ vert.co
                for axis in range(3):
                    min_co[axis] = min(min_co[axis], float(world_co[axis]))
                    max_co[axis] = max(max_co[axis], float(world_co[axis]))
        finally:
            eval_obj.to_mesh_clear()

    procedural_nodes: dict[str, list[str]] = {}
    missing_images: set[str] = set()
    for mat_name in sorted(materials_used):
        mat = materials_used[mat_name]
        if mat.node_tree is None:
            continue
        found_nodes: set[str] = set()
        for node in mat.node_tree.nodes:
            if node.bl_idname in asset_rules.FORBIDDEN_PROCEDURAL_NODES:
                found_nodes.add(node.bl_idname)
            if node.bl_idname == "ShaderNodeTexImage" and node.image is not None:
                img = node.image
                if img.packed_file is None and img.source == "FILE":
                    abs_path = Path(bpy.path.abspath(img.filepath))
                    if not abs_path.is_file():
                        missing_images.add(f"{img.name}: {img.filepath}")
        if found_nodes:
            procedural_nodes[mat_name] = sorted(found_nodes)

    world_bounds = None
    if objects and math.isfinite(min_co[0]):
        world_bounds = {
            "min": [round(v, 4) for v in min_co],
            "max": [round(v, 4) for v in max_co],
            "size": [round(max_co[i] - min_co[i], 4) for i in range(3)],
        }

    return {
        "blend_file": Path(bpy.data.filepath).name
        if bpy.data.filepath
        else "<unsaved>",
        "collections": collection_filters,
        "object_count": len(objects),
        "unique_mesh_count": len(unique_meshes),
        "evaluated_triangles": evaluated_triangles,
        "materials": sorted(materials_used),
        "meshes_without_uv": sorted(meshes_without_uv),
        "uv_out_of_bounds_meshes": sorted(uv_out_of_bounds_meshes),
        "unapplied_scale_objects": sorted(unapplied_scale_objects),
        "unapplied_rotation_objects": sorted(unapplied_rotation_objects),
        "procedural_material_nodes": procedural_nodes,
        "missing_images": sorted(missing_images),
        "non_manifold_edges": non_manifold_edges,
        "zero_area_faces": zero_area_faces,
        "world_bounds": world_bounds,
    }


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    args = parse_args(argv)
    metrics = collect_blender_metrics(args.collection)
    report = asset_rules.evaluate_asset_metrics(metrics, profile_name=args.profile)

    payload = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")

    status = "PASS" if report["passed"] else "FAIL"
    print(
        f"[{status}] profile={args.profile} objects={metrics['object_count']} "
        f"tris={metrics['evaluated_triangles']} materials={len(metrics['materials'])} "
        f"errors={len(report['errors'])} warnings={len(report['warnings'])}"
    )
    for err in report["errors"]:
        print(f"  ERROR [{err['rule']}]: {err['message']}")
    for warn in report["warnings"]:
        print(f"  WARN  [{warn['rule']}]: {warn['message']}")

    if not report["passed"] and not args.report_only:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
