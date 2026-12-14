# SPDX-License-Identifier: GPL-3.0-or-later
"""Pure-Python quality gate rules for clean flight-simulator scenery assets."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

FORBIDDEN_PROCEDURAL_NODES: frozenset[str] = frozenset(
    {
        "ShaderNodeNewGeometry",
        "ShaderNodeTexNoise",
        "ShaderNodeTexVoronoi",
        "ShaderNodeTexWave",
        "ShaderNodeTexMusgrave",
        "ShaderNodeTexMagic",
        "ShaderNodeTexGradient",
        "ShaderNodeTexBrick",
        "ShaderNodeTexChecker",
        "ShaderNodeAmbientOcclusion",
    }
)

REQUIRED_METRIC_KEYS: frozenset[str] = frozenset(
    {
        "object_count",
        "evaluated_triangles",
        "materials",
        "objects_without_material",
        "meshes_without_uv",
        "degenerate_uv_meshes",
        "unapplied_scale_objects",
        "unapplied_rotation_objects",
        "procedural_material_nodes",
        "valid_image_count",
        "opaque_materials_without_images",
        "non_uv_image_nodes",
        "unassigned_image_nodes",
        "unsaved_images",
        "missing_images",
        "wire_edges",
        "over_manifold_edges",
        "inconsistent_normal_edges",
        "zero_area_faces",
    }
)

ALL_ERROR_RULES: frozenset[str] = frozenset(
    {
        "missing_metrics",
        "empty_selection",
        "empty_geometry",
        "triangle_budget",
        "missing_materials",
        "unassigned_material",
        "material_budget",
        "missing_uv",
        "degenerate_uv",
        "unapplied_scale",
        "unapplied_rotation",
        "procedural_nodes",
        "missing_image_textures",
        "opaque_material_missing_image",
        "non_uv_image_coordinates",
        "unassigned_image_nodes",
        "unsaved_images",
        "missing_images",
        "wire_edges",
        "over_manifold_edges",
        "inconsistent_normals",
        "zero_area_faces",
        "boundary_edges",
    }
)

ALL_WARNING_RULES: frozenset[str] = frozenset(
    {
        "foundation_floating",
        "foundation_skirt",
        "uv_out_of_bounds",
        "unused_procedural_nodes",
    }
)


@dataclass(frozen=True)
class AssetProfile:
    """Quality thresholds aligned with docs/ASSET_SPEC.md."""

    name: str
    max_triangles: int
    max_materials: int
    require_materials: bool = True
    require_image_textures: bool = True
    require_uv: bool = True
    allow_procedural_nodes: bool = False
    require_applied_transform: bool = True
    max_wire_edges: int = 0
    max_over_manifold_edges: int = 0
    max_inconsistent_normal_edges: int = 0
    max_zero_area_faces: int = 0
    max_boundary_edges: int | None = None
    max_missing_images: int = 0
    warn_z_min_above_m: float = 0.05


PROFILES: dict[str, AssetProfile] = {
    "tower": AssetProfile(name="tower", max_triangles=15_000, max_materials=3),
    "tower_lod1": AssetProfile(name="tower_lod1", max_triangles=5_000, max_materials=3),
    "tower_lod2": AssetProfile(name="tower_lod2", max_triangles=1_500, max_materials=3),
    "tower_lod3": AssetProfile(name="tower_lod3", max_triangles=200, max_materials=1),
    "building": AssetProfile(name="building", max_triangles=30_000, max_materials=4),
    "building_lod1": AssetProfile(
        name="building_lod1", max_triangles=10_000, max_materials=4
    ),
    "building_lod2": AssetProfile(
        name="building_lod2", max_triangles=3_000, max_materials=3
    ),
    "building_lod3": AssetProfile(
        name="building_lod3", max_triangles=300, max_materials=1
    ),
    **{
        name: AssetProfile(
            name=name, max_triangles=limit, max_materials=count, max_boundary_edges=0
        )
        for name, limit, count in (
            ("showcase_terminal", 150_000, 6),
            ("showcase_terminal_lod1", 35_000, 6),
            ("showcase_terminal_lod2", 6_000, 4),
            ("showcase_terminal_lod3", 600, 1),
        )
    },
    "hero_terminal": AssetProfile(
        name="hero_terminal", max_triangles=60_000, max_materials=6
    ),
    "hero_terminal_lod1": AssetProfile(
        name="hero_terminal_lod1", max_triangles=20_000, max_materials=6
    ),
    "hero_terminal_lod2": AssetProfile(
        name="hero_terminal_lod2", max_triangles=5_000, max_materials=4
    ),
    "hero_terminal_lod3": AssetProfile(
        name="hero_terminal_lod3", max_triangles=500, max_materials=1
    ),
}


def get_profile(name: str) -> AssetProfile:
    if name not in PROFILES:
        valid = ", ".join(sorted(PROFILES))
        raise ValueError(f"Unknown asset profile '{name}'. Expected one of: {valid}")
    return PROFILES[name]


def evaluate_asset_metrics(
    metrics: dict[str, Any], profile_name: str = "tower"
) -> dict[str, Any]:
    """Evaluate extracted Blender asset metrics against a named ASSET_SPEC profile."""
    profile = get_profile(profile_name)
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    missing_keys = sorted(REQUIRED_METRIC_KEYS - set(metrics))
    if missing_keys:
        errors.append(
            {
                "rule": "missing_metrics",
                "message": (
                    f"Metrics payload is missing required key(s): "
                    f"{', '.join(missing_keys)}."
                ),
                "keys": missing_keys,
            }
        )
        return {
            "passed": False,
            "profile": asdict(profile),
            "errors": errors,
            "warnings": warnings,
            "metrics": metrics,
        }

    object_count = int(metrics["object_count"])
    if object_count == 0:
        errors.append(
            {
                "rule": "empty_selection",
                "message": "No mesh objects found in the inspected scope.",
            }
        )

    triangles = int(metrics["evaluated_triangles"])
    empty_mesh_objects = list(metrics.get("empty_mesh_objects", []))
    if object_count > 0 and (triangles <= 0 or empty_mesh_objects):
        errors.append(
            {
                "rule": "empty_geometry",
                "message": (
                    f"Inspected scope has empty geometry "
                    f"(triangles={triangles}, empty_objects={len(empty_mesh_objects)})."
                ),
                "triangles": triangles,
                "objects": empty_mesh_objects,
            }
        )

    if triangles > profile.max_triangles:
        errors.append(
            {
                "rule": "triangle_budget",
                "message": (
                    f"Evaluated triangle count {triangles} exceeds "
                    f"{profile.name} budget ({profile.max_triangles})."
                ),
                "actual": triangles,
                "limit": profile.max_triangles,
            }
        )

    materials = list(metrics["materials"])
    if profile.require_materials and object_count > 0 and len(materials) == 0:
        errors.append(
            {
                "rule": "missing_materials",
                "message": "No materials are assigned to any evaluated faces.",
            }
        )

    objects_without_material = list(metrics["objects_without_material"])
    if profile.require_materials and objects_without_material:
        errors.append(
            {
                "rule": "unassigned_material",
                "message": (
                    f"{len(objects_without_material)} object(s) have faces without "
                    "an assigned material."
                ),
                "objects": objects_without_material,
            }
        )

    if len(materials) > profile.max_materials:
        errors.append(
            {
                "rule": "material_budget",
                "message": (
                    f"Material count {len(materials)} exceeds "
                    f"{profile.name} budget ({profile.max_materials})."
                ),
                "actual": len(materials),
                "limit": profile.max_materials,
                "materials": materials,
            }
        )

    missing_uv = list(metrics["meshes_without_uv"])
    if profile.require_uv and missing_uv:
        errors.append(
            {
                "rule": "missing_uv",
                "message": f"{len(missing_uv)} object(s) lack UV maps.",
                "objects": missing_uv,
            }
        )

    degenerate_uv = list(metrics["degenerate_uv_meshes"])
    if profile.require_uv and degenerate_uv:
        errors.append(
            {
                "rule": "degenerate_uv",
                "message": (
                    f"{len(degenerate_uv)} object(s) have zero-area or non-finite UVs."
                ),
                "objects": degenerate_uv,
            }
        )

    unapplied_scale = list(metrics["unapplied_scale_objects"])
    if profile.require_applied_transform and unapplied_scale:
        errors.append(
            {
                "rule": "unapplied_scale",
                "message": f"{len(unapplied_scale)} object(s) have unapplied scale.",
                "objects": unapplied_scale,
            }
        )

    unapplied_rotation = list(metrics["unapplied_rotation_objects"])
    if profile.require_applied_transform and unapplied_rotation:
        errors.append(
            {
                "rule": "unapplied_rotation",
                "message": (
                    f"{len(unapplied_rotation)} object(s) have unapplied rotation."
                ),
                "objects": unapplied_rotation,
            }
        )

    procedural = dict(metrics["procedural_material_nodes"])
    if not profile.allow_procedural_nodes and procedural:
        errors.append(
            {
                "rule": "procedural_nodes",
                "message": (
                    f"{len(procedural)} material(s) depend on connected Blender "
                    "procedural/geometry nodes."
                ),
                "materials": procedural,
            }
        )

    valid_image_count = int(metrics["valid_image_count"])
    if (
        profile.require_image_textures
        and object_count > 0
        and len(materials) > 0
        and valid_image_count == 0
    ):
        errors.append(
            {
                "rule": "missing_image_textures",
                "message": (
                    "No valid image texture is connected to any active material output."
                ),
            }
        )

    opaque_without_images = list(metrics["opaque_materials_without_images"])
    if profile.require_image_textures and opaque_without_images:
        errors.append(
            {
                "rule": "opaque_material_missing_image",
                "message": (
                    f"{len(opaque_without_images)} opaque material(s) have no "
                    "connected valid image texture."
                ),
                "materials": opaque_without_images,
            }
        )

    non_uv_image_nodes = list(metrics["non_uv_image_nodes"])
    if non_uv_image_nodes:
        errors.append(
            {
                "rule": "non_uv_image_coordinates",
                "message": (
                    f"{len(non_uv_image_nodes)} connected Image Texture node(s) "
                    "use non-UV coordinates (e.g. Object/Generated)."
                ),
                "nodes": non_uv_image_nodes,
            }
        )

    unassigned_image_nodes = list(metrics["unassigned_image_nodes"])
    if unassigned_image_nodes:
        errors.append(
            {
                "rule": "unassigned_image_nodes",
                "message": (
                    f"{len(unassigned_image_nodes)} connected Image Texture node(s) "
                    "have no image assigned."
                ),
                "nodes": unassigned_image_nodes,
            }
        )

    unsaved_images = list(metrics["unsaved_images"])
    if unsaved_images:
        errors.append(
            {
                "rule": "unsaved_images",
                "message": (
                    f"{len(unsaved_images)} connected image(s) are generated or "
                    "unsaved."
                ),
                "images": unsaved_images,
            }
        )

    missing_images = list(metrics["missing_images"])
    if len(missing_images) > profile.max_missing_images:
        errors.append(
            {
                "rule": "missing_images",
                "message": (
                    f"{len(missing_images)} connected image texture reference(s) "
                    "are missing on disk."
                ),
                "images": missing_images,
            }
        )

    wire_edges = int(metrics["wire_edges"])
    if wire_edges > profile.max_wire_edges:
        errors.append(
            {
                "rule": "wire_edges",
                "message": (
                    f"Found {wire_edges} isolated wire edge(s) "
                    f"(limit {profile.max_wire_edges})."
                ),
                "actual": wire_edges,
                "limit": profile.max_wire_edges,
            }
        )

    over_manifold = int(metrics["over_manifold_edges"])
    if over_manifold > profile.max_over_manifold_edges:
        errors.append(
            {
                "rule": "over_manifold_edges",
                "message": (
                    f"Found {over_manifold} edge(s) shared by 3+ faces "
                    f"(limit {profile.max_over_manifold_edges})."
                ),
                "actual": over_manifold,
                "limit": profile.max_over_manifold_edges,
            }
        )

    inconsistent_normals = int(metrics["inconsistent_normal_edges"])
    if inconsistent_normals > profile.max_inconsistent_normal_edges:
        errors.append(
            {
                "rule": "inconsistent_normals",
                "message": (
                    f"Found {inconsistent_normals} edge(s) with inconsistent adjacent "
                    f"face normals (limit {profile.max_inconsistent_normal_edges})."
                ),
                "actual": inconsistent_normals,
                "limit": profile.max_inconsistent_normal_edges,
            }
        )

    zero_area = int(metrics["zero_area_faces"])
    if zero_area > profile.max_zero_area_faces:
        errors.append(
            {
                "rule": "zero_area_faces",
                "message": (
                    f"Found {zero_area} zero-area/degenerate face(s) "
                    f"(limit {profile.max_zero_area_faces})."
                ),
                "actual": zero_area,
                "limit": profile.max_zero_area_faces,
            }
        )

    boundary_edges = int(metrics.get("boundary_edges", 0))
    if (
        profile.max_boundary_edges is not None
        and boundary_edges > profile.max_boundary_edges
    ):
        errors.append(
            {
                "rule": "boundary_edges",
                "message": (
                    f"Found {boundary_edges} open boundary edge(s) "
                    f"(limit {profile.max_boundary_edges})."
                ),
                "actual": boundary_edges,
                "limit": profile.max_boundary_edges,
            }
        )

    unused_procedural = dict(metrics.get("unused_procedural_nodes", {}))
    if unused_procedural:
        warnings.append(
            {
                "rule": "unused_procedural_nodes",
                "message": (
                    f"{len(unused_procedural)} material(s) contain disconnected "
                    "procedural/geometry nodes; clean them up before release."
                ),
                "materials": unused_procedural,
            }
        )

    bbox = metrics.get("world_bounds")
    if isinstance(bbox, dict) and "min" in bbox:
        z_min = float(bbox["min"][2])
        if z_min > profile.warn_z_min_above_m:
            warnings.append(
                {
                    "rule": "foundation_floating",
                    "message": (
                        f"Lowest vertex Z={z_min:.3f} m is above Z=0; "
                        "verify grounding and foundation skirt."
                    ),
                    "z_min_m": z_min,
                }
            )
        elif z_min > -0.1:
            warnings.append(
                {
                    "rule": "foundation_skirt",
                    "message": (
                        f"Lowest vertex Z={z_min:.3f} m has minimal below-grade skirt; "
                        "consider extending -0.5 m to -1.0 m for sloped terrain."
                    ),
                    "z_min_m": z_min,
                }
            )

    uv_out_of_bounds = list(metrics.get("uv_out_of_bounds_meshes", []))
    if uv_out_of_bounds:
        warnings.append(
            {
                "rule": "uv_out_of_bounds",
                "message": (
                    f"{len(uv_out_of_bounds)} object(s) have UVs outside [0, 1]; "
                    "verify whether tiling/trim UVs are intentional."
                ),
                "objects": uv_out_of_bounds,
            }
        )

    return {
        "passed": not errors,
        "profile": asdict(profile),
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics,
    }
