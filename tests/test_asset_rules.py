# SPDX-License-Identifier: GPL-3.0-or-later
"""Unit tests for clean scenery asset quality gate rules."""

from __future__ import annotations

import pytest

from tools.asset_rules import evaluate_asset_metrics, get_profile


def _valid_tower_metrics() -> dict:
    return {
        "blend_file": "ROMY_Tower_clean.blend",
        "collections": ["10_LOD0"],
        "collection_prefixes": [],
        "object_count": 3,
        "unique_mesh_count": 3,
        "empty_mesh_objects": [],
        "evaluated_triangles": 8400,
        "evaluated_vertices": 5200,
        "materials": ["M_ROMY_Tower_Glass", "M_ROMY_Tower_Opaque"],
        "objects_without_material": [],
        "meshes_without_uv": [],
        "degenerate_uv_meshes": [],
        "uv_out_of_bounds_meshes": [],
        "unapplied_scale_objects": [],
        "unapplied_rotation_objects": [],
        "procedural_material_nodes": {},
        "unused_procedural_nodes": {},
        "valid_image_count": 4,
        "opaque_materials_without_images": [],
        "non_uv_image_nodes": [],
        "unassigned_image_nodes": [],
        "unsaved_images": [],
        "missing_images": [],
        "wire_edges": 0,
        "boundary_edges": 12,
        "over_manifold_edges": 0,
        "inconsistent_normal_edges": 0,
        "zero_area_faces": 0,
        "world_bounds": {
            "min": [-6.0, -6.0, -0.6],
            "max": [6.0, 6.0, 24.5],
            "size": [12.0, 12.0, 25.1],
        },
    }


def test_clean_tower_passes_with_open_boundaries() -> None:
    report = evaluate_asset_metrics(_valid_tower_metrics(), profile_name="tower")
    assert report["passed"] is True
    assert report["errors"] == []
    assert report["warnings"] == []


def test_incomplete_metrics_payload_fails_instead_of_defaulting() -> None:
    report = evaluate_asset_metrics({"object_count": 1}, profile_name="tower")
    assert report["passed"] is False
    assert [e["rule"] for e in report["errors"]] == ["missing_metrics"]


def test_empty_geometry_and_missing_materials_fail() -> None:
    metrics = _valid_tower_metrics()
    metrics["evaluated_triangles"] = 0
    metrics["empty_mesh_objects"] = ["EmptyObj"]
    metrics["materials"] = []
    metrics["objects_without_material"] = ["EmptyObj"]
    metrics["valid_image_count"] = 0

    report = evaluate_asset_metrics(metrics, profile_name="tower")
    assert report["passed"] is False
    rules = {err["rule"] for err in report["errors"]}
    assert {"empty_geometry", "missing_materials", "unassigned_material"} <= rules


def test_detects_all_geometry_uv_material_and_image_defects() -> None:
    metrics = _valid_tower_metrics()
    metrics["evaluated_triangles"] = 78_828
    metrics["materials"] = [f"mat_{i}" for i in range(30)]
    metrics["meshes_without_uv"] = ["TowerShaft"]
    metrics["degenerate_uv_meshes"] = ["RoofRail"]
    metrics["unapplied_scale_objects"] = ["ROMY_Tower_Main_LOD0"]
    metrics["unapplied_rotation_objects"] = ["ROMY_Tower_Glass_LOD0"]
    metrics["procedural_material_nodes"] = {
        "concrete": ["ShaderNodeNewGeometry", "ShaderNodeTexNoise"]
    }
    metrics["valid_image_count"] = 0
    metrics["opaque_materials_without_images"] = ["mat_0"]
    metrics["non_uv_image_nodes"] = ["concrete:Image Texture (TexCoord.Object)"]
    metrics["unassigned_image_nodes"] = ["concrete:Image Texture"]
    metrics["unsaved_images"] = ["concrete:Untitled"]
    metrics["missing_images"] = ["concrete:T_Missing.png (//textures/T_Missing.png)"]
    metrics["wire_edges"] = 5
    metrics["over_manifold_edges"] = 12
    metrics["inconsistent_normal_edges"] = 4
    metrics["zero_area_faces"] = 3

    report = evaluate_asset_metrics(metrics, profile_name="tower")
    assert report["passed"] is False
    rules = {err["rule"] for err in report["errors"]}
    assert rules == {
        "triangle_budget",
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
    }


def test_empty_selection_fails() -> None:
    metrics = _valid_tower_metrics()
    metrics["object_count"] = 0
    metrics["evaluated_triangles"] = 0
    report = evaluate_asset_metrics(metrics, profile_name="tower")
    assert report["passed"] is False
    assert any(err["rule"] == "empty_selection" for err in report["errors"])


def test_lod_profiles_including_msfs_lod3() -> None:
    metrics = _valid_tower_metrics()
    metrics["evaluated_triangles"] = 3200
    assert evaluate_asset_metrics(metrics, profile_name="tower_lod1")["passed"] is True

    lod2_report = evaluate_asset_metrics(metrics, profile_name="tower_lod2")
    assert lod2_report["passed"] is False
    assert lod2_report["errors"][0]["rule"] == "triangle_budget"

    metrics["evaluated_triangles"] = 150
    metrics["materials"] = ["M_ROMY_Tower_Opaque"]
    assert evaluate_asset_metrics(metrics, profile_name="tower_lod3")["passed"] is True

    metrics["materials"] = ["M_ROMY_Tower_Opaque", "M_ROMY_Tower_Glass"]
    lod3_mat_report = evaluate_asset_metrics(metrics, profile_name="tower_lod3")
    assert lod3_mat_report["passed"] is False
    assert lod3_mat_report["errors"][0]["rule"] == "material_budget"


def test_warnings_for_floating_uv_bounds_and_unused_procedural() -> None:
    metrics = _valid_tower_metrics()
    metrics["world_bounds"]["min"][2] = 0.25
    metrics["uv_out_of_bounds_meshes"] = ["ROMY_Tower_Main_LOD0"]
    metrics["unused_procedural_nodes"] = {"M_ROMY_Tower_Opaque": ["ShaderNodeTexNoise"]}

    report = evaluate_asset_metrics(metrics, profile_name="tower")
    assert report["passed"] is True
    warn_rules = {w["rule"] for w in report["warnings"]}
    assert warn_rules == {
        "foundation_floating",
        "uv_out_of_bounds",
        "unused_procedural_nodes",
    }


def test_warning_for_missing_below_grade_skirt() -> None:
    metrics = _valid_tower_metrics()
    metrics["world_bounds"]["min"][2] = 0.0
    report = evaluate_asset_metrics(metrics, profile_name="tower")
    assert report["passed"] is True
    assert [w["rule"] for w in report["warnings"]] == ["foundation_skirt"]


def test_unknown_profile_raises() -> None:
    with pytest.raises(ValueError, match="Unknown asset profile"):
        get_profile("nonexistent")


@pytest.mark.parametrize(
    ("profile", "triangles", "materials"),
    [
        ("showcase_terminal", 150_000, 6),
        ("showcase_terminal_lod1", 35_000, 6),
        ("showcase_terminal_lod2", 6_000, 4),
        ("showcase_terminal_lod3", 600, 1),
        ("hero_terminal", 60_000, 6),
        ("hero_terminal_lod1", 20_000, 6),
        ("hero_terminal_lod2", 5_000, 4),
        ("hero_terminal_lod3", 500, 1),
    ],
)
def test_terminal_budget_boundaries(
    profile: str, triangles: int, materials: int
) -> None:
    metrics = _valid_tower_metrics()
    if profile.startswith("showcase_terminal"):
        metrics["boundary_edges"] = 0
    metrics["evaluated_triangles"] = triangles
    metrics["materials"] = [f"material_{i}" for i in range(materials)]
    assert evaluate_asset_metrics(metrics, profile)["passed"]

    metrics["evaluated_triangles"] += 1
    report = evaluate_asset_metrics(metrics, profile)
    assert [error["rule"] for error in report["errors"]] == ["triangle_budget"]

    metrics["evaluated_triangles"] = triangles
    metrics["materials"].append("extra")
    report = evaluate_asset_metrics(metrics, profile)
    assert [error["rule"] for error in report["errors"]] == ["material_budget"]

    if profile.startswith("showcase_terminal"):
        metrics["materials"].pop()
        metrics["boundary_edges"] = 1
        report = evaluate_asset_metrics(metrics, profile)
        assert [e["rule"] for e in report["errors"]] == ["boundary_edges"]
