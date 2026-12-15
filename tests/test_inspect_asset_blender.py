# SPDX-License-Identifier: GPL-3.0-or-later
"""Integration tests executing tools/inspect_asset.py inside real Blender when installed."""

from __future__ import annotations

import json
import os
import shutil
import struct
import subprocess
import textwrap
import zlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _find_blender() -> str | None:
    mac_app = Path("/Applications/Blender.app/Contents/MacOS/Blender")
    if mac_app.is_file():
        return str(mac_app)
    if executable := shutil.which("blender"):
        return executable
    if os.name == "nt" and "PROGRAMFILES" in os.environ:
        lts = (
            Path(os.environ["PROGRAMFILES"])
            / "Blender Foundation/Blender 4.5/blender.exe"
        )
        if lts.is_file():
            return str(lts)
    return None


BLENDER_BIN = _find_blender()


def _write_tiny_png(path: Path) -> None:
    """Write a valid 2x2 RGBA PNG without external dependencies."""

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw = b"".join(b"\x00" + b"\xcc\xcc\xcc\xff" * 2 for _ in range(2))
    ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png)


@pytest.mark.skipif(BLENDER_BIN is None, reason="Blender executable not available")
def test_inspect_asset_blender_integration(tmp_path: Path) -> None:
    tex_path = tmp_path / "albedo.png"
    _write_tiny_png(tex_path)
    out_path = tmp_path / "results.json"
    driver = tmp_path / "run_cases.py"

    driver.write_text(
        textwrap.dedent(
            f"""
            import json
            import math
            import sys
            from pathlib import Path

            import bpy
            from mathutils import Quaternion

            ROOT = Path({str(ROOT)!r})
            sys.path.insert(0, str(ROOT))
            from tools import asset_rules, inspect_asset

            TEX_PATH = Path({str(tex_path)!r})
            OUT_PATH = Path({str(out_path)!r})


            def reset_scene():
                bpy.ops.wm.read_factory_settings(use_empty=True)


            def make_pbr_material(name: str, with_image: bool = True):
                mat = bpy.data.materials.new(name)
                mat.use_nodes = True
                nt = mat.node_tree
                nt.nodes.clear()
                out = nt.nodes.new("ShaderNodeOutputMaterial")
                bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
                nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
                if with_image:
                    tex = nt.nodes.new("ShaderNodeTexImage")
                    tex.image = bpy.data.images.load(str(TEX_PATH), check_existing=True)
                    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
                    nmap = nt.nodes.new("ShaderNodeNormalMap")
                    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
                return mat


            def add_cube(name: str, z_center: float = 0.4):
                bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0.0, 0.0, z_center))
                obj = bpy.context.active_object
                obj.name = name
                return obj


            def run_case(profile: str = "tower", collections=None):
                metrics = inspect_asset.collect_blender_metrics(
                    collection_filters=collections or []
                )
                return asset_rules.evaluate_asset_metrics(metrics, profile_name=profile)


            results = {{}}

            # 1. Valid PBR cube with foundation skirt -> PASS, no warnings
            reset_scene()
            cube = add_cube("ROMY_Tower_Main_LOD0", z_center=0.4)
            cube.data.materials.append(make_pbr_material("M_ROMY_Tower_Opaque"))
            results["valid_cube"] = run_case()

            # 2. Cube with zero materials -> FAIL
            reset_scene()
            add_cube("NoMatCube", z_center=0.4)
            results["no_material"] = run_case()

            # 3. Quaternion 90-degree rotated cube -> FAIL (unapplied_rotation)
            reset_scene()
            cube = add_cube("QuatRotCube", z_center=0.4)
            cube.data.materials.append(make_pbr_material("M_Valid"))
            cube.rotation_mode = "QUATERNION"
            cube.rotation_quaternion = Quaternion((0.0, 0.0, 1.0), math.radians(90.0))
            bpy.context.view_layer.update()
            results["quat_rotation"] = run_case()

            # 4. Mesh object with zero vertices/faces -> FAIL (empty_geometry)
            reset_scene()
            empty_mesh = bpy.data.meshes.new("EmptyMesh")
            empty_mesh.uv_layers.new(name="UVMap")
            empty_obj = bpy.data.objects.new("EmptyObj", empty_mesh)
            bpy.context.scene.collection.objects.link(empty_obj)
            results["empty_mesh"] = run_case()

            # 5. Single-sided glass plane (4 boundary edges) -> PASS
            reset_scene()
            bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0.0, 0.0, -0.5))
            plane = bpy.context.active_object
            plane.name = "ROMY_Tower_Glass_LOD0"
            plane.data.materials.append(make_pbr_material("M_ROMY_Tower_Glass"))
            results["single_sided_plane"] = run_case()

            # 6. Degenerate UV (all UVs collapsed to 0,0) -> FAIL (degenerate_uv)
            reset_scene()
            cube = add_cube("DegenerateUVCube", z_center=0.4)
            cube.data.materials.append(make_pbr_material("M_Valid"))
            for loop in cube.data.uv_layers.active.data:
                loop.uv = (0.0, 0.0)
            results["degenerate_uv"] = run_case()

            # 7. Connected procedural noise inside a NodeGroup -> FAIL (procedural_nodes)
            reset_scene()
            cube = add_cube("GroupNoiseCube", z_center=0.4)
            mat = make_pbr_material("M_GroupNoise")
            ng = bpy.data.node_groups.new("NoiseGroup", "ShaderNodeTree")
            ng.interface.new_socket(
                name="Fac", in_out="OUTPUT", socket_type="NodeSocketFloat"
            )
            g_out = ng.nodes.new("NodeGroupOutput")
            noise = ng.nodes.new("ShaderNodeTexNoise")
            ng.links.new(noise.outputs["Fac"], g_out.inputs["Fac"])
            group_node = mat.node_tree.nodes.new("ShaderNodeGroup")
            group_node.node_tree = ng
            bsdf = next(
                n for n in mat.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"
            )
            mat.node_tree.links.new(group_node.outputs["Fac"], bsdf.inputs["Roughness"])
            cube.data.materials.append(mat)
            results["group_noise"] = run_case()

            # 8. Disconnected procedural noise -> PASS with warning
            reset_scene()
            cube = add_cube("UnusedNoiseCube", z_center=0.4)
            mat = make_pbr_material("M_UnusedNoise")
            mat.node_tree.nodes.new("ShaderNodeTexNoise")
            cube.data.materials.append(mat)
            results["unused_noise"] = run_case()

            # 9. Object-level material slot override -> detected accurately
            reset_scene()
            cube = add_cube("ObjOverrideCube", z_center=0.4)
            cube.data.materials.append(None)
            cube.material_slots[0].link = "OBJECT"
            cube.material_slots[0].material = make_pbr_material("M_ObjectOverride")
            results["object_override"] = run_case()

            # 10. Exact collection matching ignores 10_LOD0_backup
            reset_scene()
            col_main = bpy.data.collections.new("10_LOD0")
            col_bak = bpy.data.collections.new("10_LOD0_backup")
            bpy.context.scene.collection.children.link(col_main)
            bpy.context.scene.collection.children.link(col_bak)
            cube_main = add_cube("MainObj", z_center=0.4)
            cube_main.data.materials.append(make_pbr_material("M_Main"))
            bpy.context.scene.collection.objects.unlink(cube_main)
            col_main.objects.link(cube_main)
            cube_bak = add_cube("BackupNoMatObj", z_center=0.4)
            bpy.context.scene.collection.objects.unlink(cube_bak)
            col_bak.objects.link(cube_bak)
            results["exact_collection"] = run_case(collections=["10_LOD0"])

            # 11. Partial degenerate UV (only one face collapsed) -> FAIL (degenerate_uv)
            reset_scene()
            cube = add_cube("PartialDegUVCube", z_center=0.4)
            cube.data.materials.append(make_pbr_material("M_Valid"))
            first_poly = cube.data.polygons[0]
            uv_data = cube.data.uv_layers.active.data
            for loop_idx in first_poly.loop_indices:
                uv_data[loop_idx].uv = (0.5, 0.5)
            results["partial_degenerate_uv"] = run_case()

            # 12. Second opaque material without any image -> FAIL (opaque_material_missing_image)
            reset_scene()
            cube = add_cube("MixedOpaqueCube", z_center=0.4)
            cube.data.materials.append(make_pbr_material("M_WithImage", with_image=True))
            cube.data.materials.append(make_pbr_material("M_OpaqueNoImage", with_image=False))
            cube.data.polygons[0].material_index = 1
            results["opaque_without_image"] = run_case()

            # 13. Image Texture driven by Object coordinates -> FAIL (non_uv_image_coordinates)
            reset_scene()
            cube = add_cube("ObjCoordCube", z_center=0.4)
            mat = make_pbr_material("M_ObjCoord", with_image=True)
            tex = next(
                n for n in mat.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage"
            )
            tc = mat.node_tree.nodes.new("ShaderNodeTexCoord")
            mat.node_tree.links.new(tc.outputs["Object"], tex.inputs["Vector"])
            cube.data.materials.append(mat)
            results["non_uv_image_coord"] = run_case()

            OUT_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
            """
        ),
        encoding="utf-8",
    )

    proc = subprocess.run(
        [
            BLENDER_BIN,
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "--python",
            str(driver),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"Blender failed:\n{proc.stdout}\n{proc.stderr}"
    results = json.loads(out_path.read_text(encoding="utf-8"))

    # 1. Valid cube passes cleanly
    assert results["valid_cube"]["passed"] is True
    assert results["valid_cube"]["errors"] == []
    assert results["valid_cube"]["warnings"] == []

    # 2. No material fails
    assert results["no_material"]["passed"] is False
    no_mat_rules = {e["rule"] for e in results["no_material"]["errors"]}
    assert {"missing_materials", "unassigned_material"} <= no_mat_rules

    # 3. Quaternion rotation fails
    assert results["quat_rotation"]["passed"] is False
    assert any(
        e["rule"] == "unapplied_rotation" for e in results["quat_rotation"]["errors"]
    )

    # 4. Empty mesh fails
    assert results["empty_mesh"]["passed"] is False
    assert any(e["rule"] == "empty_geometry" for e in results["empty_mesh"]["errors"])

    # 5. Single-sided plane passes and records boundary edges
    assert results["single_sided_plane"]["passed"] is True
    assert results["single_sided_plane"]["metrics"]["boundary_edges"] == 4

    # 6. Degenerate UV fails
    assert results["degenerate_uv"]["passed"] is False
    assert any(e["rule"] == "degenerate_uv" for e in results["degenerate_uv"]["errors"])

    # 7. Procedural noise inside NodeGroup fails
    assert results["group_noise"]["passed"] is False
    assert any(
        e["rule"] == "procedural_nodes" for e in results["group_noise"]["errors"]
    )

    # 8. Unused procedural noise warns but passes
    assert results["unused_noise"]["passed"] is True
    assert any(
        w["rule"] == "unused_procedural_nodes"
        for w in results["unused_noise"]["warnings"]
    )

    # 9. Object-level material slot override is resolved and passes
    assert results["object_override"]["passed"] is True
    assert results["object_override"]["metrics"]["materials"] == ["M_ObjectOverride"]

    # 10. Exact collection match ignores 10_LOD0_backup
    assert results["exact_collection"]["passed"] is True
    assert results["exact_collection"]["metrics"]["object_count"] == 1

    # 11. Single collapsed UV face fails
    assert results["partial_degenerate_uv"]["passed"] is False
    assert any(
        e["rule"] == "degenerate_uv" for e in results["partial_degenerate_uv"]["errors"]
    )

    # 12. Opaque material without image fails even if another material has an image
    assert results["opaque_without_image"]["passed"] is False
    assert any(
        e["rule"] == "opaque_material_missing_image"
        for e in results["opaque_without_image"]["errors"]
    )

    # 13. Non-UV (Object) image coordinates fail
    assert results["non_uv_image_coord"]["passed"] is False
    assert any(
        e["rule"] == "non_uv_image_coordinates"
        for e in results["non_uv_image_coord"]["errors"]
    )


@pytest.mark.skipif(BLENDER_BIN is None, reason="Blender executable not available")
def test_rjnw_sign_counters():
    from airports.RJNW.scenery._common.fonts import font_path

    try:
        font_path()
    except FileNotFoundError as error:
        pytest.skip(str(error))
    subprocess.run(
        [
            BLENDER_BIN,
            "-b",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "-P",
            str(ROOT / "tests/rjnw_glyphs_blender.py"),
        ],
        check=True,
    )
