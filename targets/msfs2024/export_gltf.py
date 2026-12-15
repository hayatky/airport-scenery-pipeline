# SPDX-License-Identifier: GPL-3.0-or-later
"""Export a prepared four-LOD model with the Asobo glTF extension."""

import json
import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from targets.msfs2024.asobo import enable_asobo

export_texturelib_with_gltf = enable_asobo()
work = Path(bpy.data.filepath).parent
config = json.loads(
    Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8")
)
asset = config["asset"]
packed = work / "packed"
sets = config.get("materials") or {"": config["prefix"]}
images_by_role = {}
for role, prefix in sets.items():
    meta = json.loads((packed / f"{prefix}.json").read_text(encoding="utf-8"))
    if not meta["flip_normal_y"] or meta["msfs_normal_y"] != "-Y":
        raise ValueError("Pack DirectX normals before exporting")
    if asset == "RJNW_Tower" and role == "Opaque" and not meta.get("msfs_cab_patches"):
        raise ValueError("Rebuild RJNW tower textures with RJNW _common.workflow.run")
    images_by_role[role] = {
        key: bpy.data.images.load(str(packed / f"msfs2024/{prefix}_{key}.png"))
        for key in ("ALBD", "COMP", "NORM", "EMIS")
    }
if asset == "RJNW_Tower":
    from airports.RJNW.scenery._common.msfs_night import cab_uv

    cab_uv(bpy.data.objects)
if asset == "ROMY_Tower":
    from airports.ROMY.scenery.tower.maps import (
        light_console_surfaces,
        separate_unlit_red,
    )

    separate_unlit_red(bpy.data.objects[config["msfs_unlit_red_object"]].data)
    for lod in (0, 1):
        light_console_surfaces(bpy.data.objects[f"{asset}_Consoles_LOD{lod}"].data)
collections = []
for i in range(4):
    name = f"{i + 1}0_LOD{i}"
    collections.append(
        bpy.data.collections.get(name) or bpy.data.collections[name + ".000"]
    )
materials = {
    obj.material_slots[index].material
    for col in collections
    for obj in col.objects
    if obj.type == "MESH"
    for index in {face.material_index for face in obj.data.polygons}
    if index < len(obj.material_slots) and obj.material_slots[index].material
}
for mat in sorted(materials, key=lambda mat: mat.name):
    images = images_by_role[
        mat.name.removeprefix(f"M_{asset}_") if "materials" in config else ""
    ]
    glass = config.get("has_glass", True) and mat.name.endswith("_Glass")
    mat.msfs_material_type = "msfs_glass" if glass else "msfs_standard"
    mat.msfs_alpha_mode = "BLEND" if glass else "OPAQUE"
    mat.msfs_base_color_texture = images["ALBD"]
    mat.msfs_occlusion_metallic_roughness_texture = images["COMP"]
    mat.msfs_normal_texture = images["NORM"]
    mat.msfs_emissive_texture = images["EMIS"]
    mat.msfs_emissive_factor = (1, 1, 1)
    night_scale = None if glass else config.get("msfs_night_emissive_scale")
    mat.msfs_day_night_cycle = night_scale is not None
    mat.msfs_emissive_scale = night_scale if night_scale is not None else 1
    mat.msfs_metallic_factor = mat.msfs_roughness_factor = 1
    if glass:
        # Multi-atlas glass already carries alpha and roughness in ALBD and COMP.
        multi = "materials" in config
        factors = config.get("msfs_glass_factors", {})
        mat.msfs_base_color_factor = factors.get(
            "base_color", (1, 1, 1, 1 if multi else 0.19)
        )
        mat.msfs_roughness_factor = factors.get("roughness", 1 if multi else 0.07)
        mat.msfs_metallic_factor = factors.get("metallic", 0)
out = work / "official" / asset
out.mkdir(parents=True, exist_ok=True)
paths = []
for i, col in enumerate(collections):
    col.hide_viewport = col.hide_render = False
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for mesh in col.objects:
        # Blender 4.5 cannot calculate tangents on n-gons. Triangulate only
        # those faces in the unsaved export session, preserving the source.
        if mesh.type == "MESH" and any(len(p.vertices) > 4 for p in mesh.data.polygons):
            bm = bmesh.new()
            try:
                bm.from_mesh(mesh.data)
                bmesh.ops.triangulate(
                    bm, faces=[f for f in bm.faces if len(f.verts) > 4]
                )
                bm.to_mesh(mesh.data)
                mesh.data.update()
            finally:
                bm.free()
        mesh.select_set(True)
    path = out / f"{asset}_LOD{i}.gltf"
    result = bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLTF_SEPARATE",
        export_texture_dir="../texture",
        use_selection=True,
        export_tangents=True,
        export_yup=True,
        export_animations=False,
    )
    if result != {"FINISHED"}:
        raise RuntimeError(result)
    doc = json.loads(path.read_text(encoding="utf-8"))
    for model in doc["meshes"]:
        if any("TANGENT" not in p["attributes"] for p in model["primitives"]):
            raise ValueError(f"Missing tangents in {path.name}: {model.get('name')}")
    print(doc["asset"])
    paths.append(str(path))

export_texturelib_with_gltf(paths)
