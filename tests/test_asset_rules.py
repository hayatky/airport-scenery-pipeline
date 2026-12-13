# SPDX-License-Identifier: GPL-3.0-or-later
"""Unit tests for clean scenery asset quality gate rules."""

from __future__ import annotations

import pytest

from tools.asset_rules import evaluate_asset_metrics, get_profile


def _valid_tower_metrics() -> dict:
    return {
        "blend_file": "ROMY_Tower_clean.blend",
        "collections": ["10_LOD0"],
        "object_count": 3,
        "unique_mesh_count": 3,
        "evaluated_triangles": 8400,
        "materials": ["M_ROMY_Tower_Glass", "M_ROMY_Tower_Opaque"],
        "meshes_without_uv": [],
        "uv_out_of_bounds_meshes": [],
        "unapplied_scale_objects": [],
        "unapplied_rotation_objects": [],
        "procedural_material_nodes": {},
        "missing_images": [],
        "non_manifold_edges": 0,
        "zero_area_faces": 0,
        "world_bounds": {
            "min": [-6.0, -6.0, -0.6],
            "max": [6.0, 6.0, 24.5],
            "size": [12.0, 12.0, 25.1],
        },
    }


def test_clean_tower_passes_without_warnings() -> None:
    report = evaluate_asset_metrics(_valid_tower_metrics(), profile_name="tower")
    assert report["passed"] is True
    assert report["errors"] == []
    assert report["warnings"] == []


def test_detects_reference_style_defects() -> None:
    metrics = _valid_tower_metrics()
    metrics["evaluated_triangles"] = 78_828
    metrics["materials"] = [f"mat_{i}" for i in range(30)]
    metrics["meshes_without_uv"] = ["TowerShaft", "RoofRail"]
    metrics["unapplied_scale_objects"] = ["ROMY_Tower_Main_LOD0"]
    metrics["unapplied_rotation_objects"] = ["ROMY_Tower_Glass_LOD0"]
    metrics["procedural_material_nodes"] = {
        "concrete": ["ShaderNodeNewGeometry", "ShaderNodeTexNoise"]
    }
    metrics["missing_images"] = ["T_Missing.png: //textures/T_Missing.png"]
    metrics["non_manifold_edges"] = 12
    metrics["zero_area_faces"] = 3

    report = evaluate_asset_metrics(metrics, profile_name="tower")
    assert report["passed"] is False
    rules = {err["rule"] for err in report["errors"]}
    assert rules == {
        "triangle_budget",
        "material_budget",
        "missing_uv",
        "unapplied_scale",
        "unapplied_rotation",
        "procedural_nodes",
        "missing_images",
        "non_manifold_edges",
        "zero_area_faces",
    }


def test_empty_selection_fails() -> None:
    metrics = _valid_tower_metrics()
    metrics["object_count"] = 0
    metrics["evaluated_triangles"] = 0
    report = evaluate_asset_metrics(metrics, profile_name="tower")
    assert report["passed"] is False
    assert any(err["rule"] == "empty_selection" for err in report["errors"])


def test_lod_profiles_enforce_tighter_budgets() -> None:
    metrics = _valid_tower_metrics()
    metrics["evaluated_triangles"] = 3200
    assert evaluate_asset_metrics(metrics, profile_name="tower_lod1")["passed"] is True
    lod2_report = evaluate_asset_metrics(metrics, profile_name="tower_lod2")
    assert lod2_report["passed"] is False
    assert lod2_report["errors"][0]["rule"] == "triangle_budget"


def test_warnings_for_floating_skirt_and_uv_bounds() -> None:
    metrics = _valid_tower_metrics()
    metrics["world_bounds"]["min"][2] = 0.25
    metrics["uv_out_of_bounds_meshes"] = ["ROMY_Tower_Main_LOD0"]
    report = evaluate_asset_metrics(metrics, profile_name="tower")
    assert report["passed"] is True
    warn_rules = {w["rule"] for w in report["warnings"]}
    assert warn_rules == {"foundation_floating", "uv_out_of_bounds"}


def test_warning_for_missing_below_grade_skirt() -> None:
    metrics = _valid_tower_metrics()
    metrics["world_bounds"]["min"][2] = 0.0
    report = evaluate_asset_metrics(metrics, profile_name="tower")
    assert report["passed"] is True
    assert [w["rule"] for w in report["warnings"]] == ["foundation_skirt"]


def test_unknown_profile_raises() -> None:
    with pytest.raises(ValueError, match="Unknown asset profile"):
        get_profile("nonexistent")
