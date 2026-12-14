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
        help=(
            "Exact collection name to inspect (repeatable). "
            "Defaults to all mesh objects if neither --collection nor "
            "--collection-prefix is provided."
        ),
    )
    parser.add_argument(
        "--collection-prefix",
        action="append",
        default=[],
        help="Collection name prefix to inspect (repeatable, e.g. for legacy ROMY).",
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
        help="Exit 0 even when quality gates fail (useful for auditing references).",
    )
    parser.add_argument("--all-lods", action="store_true")
    parser.add_argument(
        "--profile-family",
        choices=("tower", "building", "hero_terminal", "showcase_terminal"),
    )
    parser.add_argument("--strict-warnings", action="store_true")
    args = parser.parse_args(argv)
    if args.all_lods and (args.collection or args.collection_prefix):
        parser.error("--all-lods selects its own collections")
    if args.profile_family and not args.all_lods:
        parser.error("--profile-family requires --all-lods")
    return args


def _select_mesh_objects(
    bpy_mod: Any,
    exact_collections: list[str],
    prefix_collections: list[str],
) -> list[Any]:
    if not exact_collections and not prefix_collections:
        return sorted(
            (obj for obj in bpy_mod.context.scene.objects if obj.type == "MESH"),
            key=lambda obj: obj.name,
        )

    matched: dict[str, Any] = {}
    for col in bpy_mod.data.collections:
        is_exact = col.name in exact_collections
        is_prefix = any(col.name.startswith(p) for p in prefix_collections)
        if is_exact or is_prefix:
            for obj in col.all_objects:
                if obj.type == "MESH":
                    matched[obj.name] = obj
    return [matched[name] for name in sorted(matched)]


def _collect_reachable_nodes(
    node_tree: Any,
    visited_trees: set[int] | None = None,
) -> tuple[list[Any], list[Any]]:
    """Return (reachable_nodes, all_nodes) including recursive ShaderNodeGroup trees."""
    if node_tree is None:
        return [], []
    if visited_trees is None:
        visited_trees = set()
    tree_id = node_tree.as_pointer()
    if tree_id in visited_trees:
        return [], []
    visited_trees.add(tree_id)

    all_nodes: list[Any] = list(node_tree.nodes)
    outputs = [n for n in node_tree.nodes if n.bl_idname == "ShaderNodeOutputMaterial"]
    active_outputs = [n for n in outputs if getattr(n, "is_active_output", False)]
    roots = active_outputs or outputs

    reachable_ids: set[int] = set()
    reachable: list[Any] = []
    stack = list(roots)

    while stack:
        node = stack.pop()
        node_id = node.as_pointer()
        if node_id in reachable_ids:
            continue
        reachable_ids.add(node_id)
        reachable.append(node)

        for inp in node.inputs:
            for link in inp.links:
                if link.from_node is not None:
                    stack.append(link.from_node)

        if node.bl_idname == "ShaderNodeGroup" and getattr(node, "node_tree", None):
            sub_tree = node.node_tree
            sub_id = sub_tree.as_pointer()
            if sub_id not in visited_trees:
                visited_trees.add(sub_id)
                all_nodes.extend(sub_tree.nodes)
                sub_outputs = [
                    n for n in sub_tree.nodes if n.bl_idname == "NodeGroupOutput"
                ]
                stack.extend(sub_outputs or list(sub_tree.nodes))

    return reachable, all_nodes


def _vector_uses_non_uv_coordinates(vector_input: Any) -> str | None:
    """Trace a Vector input backward and return the offending non-UV socket name, if any."""
    if not vector_input or not vector_input.links:
        return None  # Default Image Texture vector in Blender is UV.

    visited: set[int] = set()
    stack = [link for link in vector_input.links]
    while stack:
        link = stack.pop()
        from_node = link.from_node
        from_socket = link.from_socket
        if from_node is None:
            continue
        if from_node.bl_idname == "ShaderNodeTexCoord":
            if from_socket.name != "UV":
                return f"TexCoord.{from_socket.name}"
            continue
        if from_node.bl_idname == "ShaderNodeUVMap":
            continue
        if from_node.bl_idname == "ShaderNodeNewGeometry":
            return f"NewGeometry.{from_socket.name}"

        node_id = from_node.as_pointer()
        if node_id in visited:
            continue
        visited.add(node_id)
        for inp in from_node.inputs:
            stack.extend(inp.links)
    return None


def _is_translucent_material(mat_name: str, reachable_nodes: list[Any]) -> bool:
    """Heuristic for glass/translucent materials that may legitimately omit color maps."""
    if "glass" in mat_name.lower():
        return True
    for node in reachable_nodes:
        if node.bl_idname in {"ShaderNodeBsdfGlass", "ShaderNodeBsdfTransparent"}:
            return True
        if node.bl_idname == "ShaderNodeBsdfPrincipled":
            alpha_in = node.inputs.get("Alpha")
            if (
                alpha_in
                and not alpha_in.is_linked
                and float(alpha_in.default_value) < 0.99
            ):
                return True
            trans_in = node.inputs.get("Transmission Weight") or node.inputs.get(
                "Transmission"
            )
            if (
                trans_in
                and not trans_in.is_linked
                and float(trans_in.default_value) > 0.01
            ):
                return True
    return False


def _inspect_material_graph(
    bpy_mod: Any,
    mat_name: str,
    mat: Any,
) -> dict[str, Any]:
    """Inspect reachable and disconnected nodes/images in a Blender material."""
    reachable, all_nodes = _collect_reachable_nodes(mat.node_tree)
    reachable_ids = {n.as_pointer() for n in reachable}

    connected_forbidden: set[str] = set()
    unused_forbidden: set[str] = set()
    unassigned_image_nodes: list[str] = []
    non_uv_image_nodes: list[str] = []
    unsaved_images: set[str] = set()
    missing_images: set[str] = set()
    valid_images: set[str] = set()
    absolute_paths: set[str] = set()

    for node in all_nodes:
        is_reachable = node.as_pointer() in reachable_ids
        if node.bl_idname in asset_rules.FORBIDDEN_PROCEDURAL_NODES:
            if is_reachable:
                connected_forbidden.add(node.bl_idname)
            else:
                unused_forbidden.add(node.bl_idname)

        if is_reachable and node.bl_idname == "ShaderNodeTexImage":
            bad_coord = _vector_uses_non_uv_coordinates(node.inputs.get("Vector"))
            if bad_coord is not None:
                non_uv_image_nodes.append(f"{mat_name}:{node.name} ({bad_coord})")

            img = node.image
            if img is None:
                unassigned_image_nodes.append(f"{mat_name}:{node.name}")
                continue
            if img.source == "GENERATED" or (
                img.packed_file is None and not img.filepath
            ):
                unsaved_images.add(f"{mat_name}:{img.name}")
                continue
            if img.packed_file is None and img.source == "FILE":
                if not img.filepath.startswith("//"):
                    absolute_paths.add(img.filepath)
                abs_path = Path(bpy_mod.path.abspath(img.filepath))
                if not abs_path.is_file():
                    missing_images.add(f"{mat_name}:{img.name} ({img.filepath})")
                    continue
            valid_images.add(img.name)

    is_translucent = _is_translucent_material(mat_name, reachable)
    return {
        "connected_forbidden": sorted(connected_forbidden),
        "unused_forbidden": sorted(unused_forbidden),
        "unassigned_image_nodes": sorted(unassigned_image_nodes),
        "non_uv_image_nodes": sorted(non_uv_image_nodes),
        "unsaved_images": sorted(unsaved_images),
        "missing_images": sorted(missing_images),
        "valid_images": valid_images,
        "absolute_paths": absolute_paths,
        "opaque_without_image": (not is_translucent) and (len(valid_images) == 0),
    }


def collect_blender_metrics(
    collection_filters: list[str] | None = None,
    collection_prefixes: list[str] | None = None,
) -> dict[str, Any]:
    import bmesh
    import bpy
    from mathutils import Vector

    exact_filters = list(collection_filters or [])
    prefix_filters = list(collection_prefixes or [])
    depsgraph = bpy.context.evaluated_depsgraph_get()
    objects = _select_mesh_objects(bpy, exact_filters, prefix_filters)

    unique_meshes: set[str] = set()
    empty_mesh_objects: list[str] = []
    objects_without_material: list[str] = []
    meshes_without_uv: list[str] = []
    degenerate_uv_meshes: list[str] = []
    uv_out_of_bounds_meshes: list[str] = []
    unapplied_scale_objects: list[str] = []
    unapplied_rotation_objects: list[str] = []
    materials_used: dict[str, Any] = {}

    evaluated_triangles = 0
    evaluated_vertices = 0
    wire_edges = 0
    boundary_edges = 0
    over_manifold_edges = 0
    inconsistent_normal_edges = 0
    zero_area_faces = 0

    min_co = [math.inf, math.inf, math.inf]
    max_co = [-math.inf, -math.inf, -math.inf]

    for obj in objects:
        unique_meshes.add(obj.data.name)

        _, world_rot, world_scale = obj.matrix_world.decompose()
        if any(abs(s - 1.0) > 1e-4 for s in world_scale):
            unapplied_scale_objects.append(obj.name)
        if abs(world_rot.angle) > 1e-4:
            unapplied_rotation_objects.append(obj.name)

        eval_obj = obj.evaluated_get(depsgraph)
        eval_mesh = eval_obj.to_mesh()
        try:
            eval_mesh.calc_loop_triangles()
            tri_count = len(eval_mesh.loop_triangles)
            evaluated_triangles += tri_count
            evaluated_vertices += len(eval_mesh.vertices)

            if tri_count == 0:
                empty_mesh_objects.append(obj.name)
                continue

            # Resolve materials actually assigned to evaluated polygons via object slots.
            slots = eval_obj.material_slots
            used_indices = {poly.material_index for poly in eval_mesh.polygons}
            has_unassigned = False
            for idx in used_indices:
                mat = slots[idx].material if 0 <= idx < len(slots) else None
                if mat is None:
                    has_unassigned = True
                else:
                    materials_used[mat.name] = mat
            if has_unassigned or not used_indices:
                objects_without_material.append(obj.name)

            # Inspect evaluated UVs (presence, per-triangle area/finiteness, bounds).
            if not eval_mesh.uv_layers:
                meshes_without_uv.append(obj.name)
            else:
                uv_layer = eval_mesh.uv_layers.active or eval_mesh.uv_layers[0]
                uv_data = uv_layer.data
                has_degenerate_tri = False
                has_non_finite = False
                out_of_bounds = False

                for tri in eval_mesh.loop_triangles:
                    l0, l1, l2 = tri.loops
                    uv0 = uv_data[l0].uv
                    uv1 = uv_data[l1].uv
                    uv2 = uv_data[l2].uv
                    coords = (uv0.x, uv0.y, uv1.x, uv1.y, uv2.x, uv2.y)
                    if not all(math.isfinite(c) for c in coords):
                        has_non_finite = True
                        break
                    if any(c < -1e-4 or c > 1.0 + 1e-4 for c in coords):
                        out_of_bounds = True
                    area = 0.5 * abs(
                        (uv1.x - uv0.x) * (uv2.y - uv0.y)
                        - (uv2.x - uv0.x) * (uv1.y - uv0.y)
                    )
                    if area <= 1e-10:
                        has_degenerate_tri = True

                if has_non_finite or has_degenerate_tri:
                    degenerate_uv_meshes.append(obj.name)
                if out_of_bounds:
                    uv_out_of_bounds_meshes.append(obj.name)

            # Classify topology defects without falsely penalizing open boundaries.
            bm = bmesh.new()
            try:
                bm.from_mesh(eval_mesh)
                for edge in bm.edges:
                    face_count = len(edge.link_faces)
                    if face_count == 0:
                        wire_edges += 1
                    elif face_count == 1:
                        boundary_edges += 1
                    elif face_count == 2:
                        if not edge.is_contiguous:
                            inconsistent_normal_edges += 1
                    else:
                        over_manifold_edges += 1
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
    unused_procedural_nodes: dict[str, list[str]] = {}
    opaque_materials_without_images: list[str] = []
    non_uv_image_nodes: list[str] = []
    unassigned_image_nodes: list[str] = []
    unsaved_images: set[str] = set()
    missing_images: set[str] = set()
    valid_images: set[str] = set()
    absolute_paths: set[str] = set()

    for mat_name in sorted(materials_used):
        mat_info = _inspect_material_graph(bpy, mat_name, materials_used[mat_name])
        if mat_info["connected_forbidden"]:
            procedural_nodes[mat_name] = mat_info["connected_forbidden"]
        if mat_info["unused_forbidden"]:
            unused_procedural_nodes[mat_name] = mat_info["unused_forbidden"]
        if mat_info["opaque_without_image"]:
            opaque_materials_without_images.append(mat_name)
        non_uv_image_nodes.extend(mat_info["non_uv_image_nodes"])
        unassigned_image_nodes.extend(mat_info["unassigned_image_nodes"])
        unsaved_images.update(mat_info["unsaved_images"])
        missing_images.update(mat_info["missing_images"])
        valid_images.update(mat_info["valid_images"])
        absolute_paths.update(mat_info["absolute_paths"])

    nested = set()
    for col in bpy.data.collections:
        if (
            (not exact_filters and not prefix_filters)
            or col.name in exact_filters
            or any(col.name.startswith(p) for p in prefix_filters)
        ):
            nested.update(
                obj.name for obj in col.all_objects if obj.name not in col.objects
            )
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
        "collections": exact_filters,
        "collection_prefixes": prefix_filters,
        "object_count": len(objects),
        "nested_collection_objects": sorted(nested),
        "unapplied_modifier_objects": sorted(
            obj.name for obj in objects if obj.modifiers
        ),
        "absolute_image_paths": sorted(absolute_paths),
        "unused_font_count": sum(font.users == 0 for font in bpy.data.fonts),
        "ngon_faces": sum(
            len(poly.vertices) > 4 for obj in objects for poly in obj.data.polygons
        ),
        "unique_mesh_count": len(unique_meshes),
        "empty_mesh_objects": sorted(empty_mesh_objects),
        "evaluated_triangles": evaluated_triangles,
        "evaluated_vertices": evaluated_vertices,
        "materials": sorted(materials_used),
        "objects_without_material": sorted(objects_without_material),
        "meshes_without_uv": sorted(meshes_without_uv),
        "degenerate_uv_meshes": sorted(degenerate_uv_meshes),
        "uv_out_of_bounds_meshes": sorted(uv_out_of_bounds_meshes),
        "unapplied_scale_objects": sorted(unapplied_scale_objects),
        "unapplied_rotation_objects": sorted(unapplied_rotation_objects),
        "procedural_material_nodes": procedural_nodes,
        "unused_procedural_nodes": unused_procedural_nodes,
        "valid_image_count": len(valid_images),
        "opaque_materials_without_images": sorted(opaque_materials_without_images),
        "non_uv_image_nodes": sorted(non_uv_image_nodes),
        "unassigned_image_nodes": sorted(unassigned_image_nodes),
        "unsaved_images": sorted(unsaved_images),
        "missing_images": sorted(missing_images),
        "wire_edges": wire_edges,
        "boundary_edges": boundary_edges,
        "over_manifold_edges": over_manifold_edges,
        "inconsistent_normal_edges": inconsistent_normal_edges,
        "zero_area_faces": zero_area_faces,
        "world_bounds": world_bounds,
    }


def inspect(collections, prefixes, profile, strict):
    metrics = collect_blender_metrics(
        collection_filters=collections, collection_prefixes=prefixes
    )
    report = asset_rules.evaluate_asset_metrics(metrics, profile_name=profile)
    if strict and report["warnings"]:
        report["passed"] = False
    status = "PASS" if report["passed"] else "FAIL"
    print(
        f"[{status}] profile={profile} objects={metrics['object_count']} "
        f"tris={metrics['evaluated_triangles']} verts={metrics['evaluated_vertices']} "
        f"materials={len(metrics['materials'])} images={metrics['valid_image_count']} "
        f"errors={len(report['errors'])} warnings={len(report['warnings'])}"
    )
    for err in report["errors"]:
        print(f"  ERROR [{err['rule']}]: {err['message']}")
    for warn in report["warnings"]:
        print(f"  WARN  [{warn['rule']}]: {warn['message']}")

    return report


def lod_collection(name, collections):
    # The XPlane2Blender migration may rename roots while opening a file.
    if name not in collections and name + ".000" in collections:
        return name + ".000"
    return name


def main() -> int:
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    args = parse_args(argv)
    if args.all_lods:
        import bpy

        family = args.profile_family or args.profile.split("_lod")[0]
        lods = {}
        for i in range(4):
            name = f"{i + 1}0_LOD{i}"
            profile = family if i == 0 else f"{family}_lod{i}"
            lods[name] = inspect(
                [lod_collection(name, bpy.data.collections)],
                [],
                profile,
                args.strict_warnings,
            )
        report = dict(
            passed=all(r["passed"] for r in lods.values()),
            profile_family=family,
            lods=lods,
        )
    else:
        report = inspect(
            args.collection, args.collection_prefix, args.profile, args.strict_warnings
        )
    payload = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    elif args.all_lods:
        print(payload)
    if not report["passed"] and not args.report_only:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
