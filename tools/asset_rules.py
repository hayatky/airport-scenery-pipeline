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


@dataclass(frozen=True)
class AssetProfile:
    """Quality thresholds defined by docs/ASSET_SPEC.md."""

    name: str
    max_triangles: int
    max_materials: int
    require_uv: bool = True
    allow_procedural_nodes: bool = False
    require_applied_transform: bool = True
    max_non_manifold_edges: int = 0
    max_zero_area_faces: int = 0
    max_missing_images: int = 0
    warn_z_min_above_m: float = 0.05


PROFILES: dict[str, AssetProfile] = {
    "tower": AssetProfile(name="tower", max_triangles=15_000, max_materials=3),
    "tower_lod1": AssetProfile(name="tower_lod1", max_triangles=5_000, max_materials=3),
    "tower_lod2": AssetProfile(name="tower_lod2", max_triangles=1_500, max_materials=3),
    "building": AssetProfile(name="building", max_triangles=30_000, max_materials=4),
    "building_lod1": AssetProfile(
        name="building_lod1", max_triangles=10_000, max_materials=4
    ),
    "building_lod2": AssetProfile(
        name="building_lod2", max_triangles=3_000, max_materials=3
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

    object_count = int(metrics.get("object_count", 0))
    if object_count == 0:
        errors.append(
            {
                "rule": "empty_selection",
                "message": "No mesh objects found in the inspected scope.",
            }
        )

    triangles = int(metrics.get("evaluated_triangles", 0))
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

    materials = list(metrics.get("materials", []))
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

    missing_uv = list(metrics.get("meshes_without_uv", []))
    if profile.require_uv and missing_uv:
        errors.append(
            {
                "rule": "missing_uv",
                "message": f"{len(missing_uv)} mesh(es) lack UV maps.",
                "meshes": missing_uv,
            }
        )

    unapplied_scale = list(metrics.get("unapplied_scale_objects", []))
    if profile.require_applied_transform and unapplied_scale:
        errors.append(
            {
                "rule": "unapplied_scale",
                "message": f"{len(unapplied_scale)} object(s) have unapplied scale.",
                "objects": unapplied_scale,
            }
        )

    unapplied_rotation = list(metrics.get("unapplied_rotation_objects", []))
    if profile.require_applied_transform and unapplied_rotation:
        errors.append(
            {
                "rule": "unapplied_rotation",
                "message": f"{len(unapplied_rotation)} object(s) have unapplied rotation.",
                "objects": unapplied_rotation,
            }
        )

    procedural = dict(metrics.get("procedural_material_nodes", {}))
    if not profile.allow_procedural_nodes and procedural:
        errors.append(
            {
                "rule": "procedural_nodes",
                "message": (
                    f"{len(procedural)} material(s) depend on Blender procedural/geometry nodes."
                ),
                "materials": procedural,
            }
        )

    missing_images = list(metrics.get("missing_images", []))
    if len(missing_images) > profile.max_missing_images:
        errors.append(
            {
                "rule": "missing_images",
                "message": f"{len(missing_images)} image texture reference(s) are missing on disk.",
                "images": missing_images,
            }
        )

    non_manifold = int(metrics.get("non_manifold_edges", 0))
    if non_manifold > profile.max_non_manifold_edges:
        errors.append(
            {
                "rule": "non_manifold_edges",
                "message": (
                    f"Found {non_manifold} non-manifold edge(s) "
                    f"(limit {profile.max_non_manifold_edges})."
                ),
                "actual": non_manifold,
                "limit": profile.max_non_manifold_edges,
            }
        )

    zero_area = int(metrics.get("zero_area_faces", 0))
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
                    f"{len(uv_out_of_bounds)} mesh(es) have UVs outside [0, 1]; "
                    "verify whether tiling/trim UVs are intentional."
                ),
                "meshes": uv_out_of_bounds,
            }
        )

    return {
        "passed": not errors,
        "profile": asdict(profile),
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics,
    }
