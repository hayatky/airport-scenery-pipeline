# SPDX-License-Identifier: GPL-3.0-or-later
"""Run in Blender on a fresh local extraction. Probe never writes to SDK sources."""

import json
import sys
from pathlib import Path

import bpy

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
probe = "--probe" in sys.argv
# Asobo's import hook rejects the untagged source GLBs. Use --factory-startup.
if "io_scene_gltf2_msfs_2024" in bpy.context.preferences.addons:
    raise RuntimeError("Start with --factory-startup and the Asobo add-on disabled")

library = root / "probe" if probe else root / "project/PackageSources/modelLib"
paths = []
rows = json.loads((root / "projected.json").read_text())
street = root / "street.json"
if street.exists():
    rows.extend(json.loads(street.read_text()))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
pending = []
for r in rows:
    asset = r["asset"]
    target = library / asset / f"{asset}_LOD{r.get('lod', 0)}.gltf"
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.import_scene.gltf(filepath=str(root / "projected" / (r["name"] + ".glb")))
    (obj,) = bpy.context.selected_objects
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if "lod" not in r and any(abs(v.co.z) > 1e-5 for v in obj.data.vertices):
        raise ValueError("Not at local ground level")
    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)
    pending.append((r, target, obj))

if not probe:
    from asobo import enable_asobo

    texturelib = enable_asobo()

for r, target, obj in pending:
    blend = r["asset"].startswith("RJSM_AP01_")
    asset = r["asset"]
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    if list(bpy.context.scene.objects) != [obj] or bpy.context.selected_objects != [
        obj
    ]:
        raise ValueError(f"Unexpected objects while exporting {asset}")
    if not probe:
        mat = bpy.data.materials.new("M_" + asset)
        mat.use_nodes = True
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        mat.msfs_material_type = "msfs_standard"
        mat.msfs_alpha_mode = "BLEND" if blend else "OPAQUE"
        if blend:
            mat.msfs_base_color_factor = (1, 1, 1, 1)
        for suffix, slot in [
            ("ALBD", "base_color"),
            ("COMP", "occlusion_metallic_roughness"),
            ("NORM", "normal"),
        ]:
            image = bpy.data.images.load(
                str(
                    root
                    / "maps"
                    / f"{asset.split('_')[0]}_{asset.split('_')[1]}_{r['material']}_{suffix}.png"
                ),
                check_existing=True,
            )
            setattr(mat, f"msfs_{slot}_texture", image)
        if r["material"] == "Street":
            mat.msfs_emissive_texture = bpy.data.images.load(
                str(root / f"maps/{asset.rsplit('_', 1)[0]}_Street_EMIS.png"),
                check_existing=True,
            )
            mat.msfs_day_night_cycle = True
            mat.msfs_emissive_factor = (1, 1, 1)
            mat.msfs_emissive_scale = 4
        mat.msfs_metallic_factor = mat.msfs_roughness_factor = 1
    bpy.ops.export_scene.gltf(
        filepath=str(target),
        export_format="GLTF_SEPARATE",
        export_texture_dir="../texture",
        use_selection=True,
        export_tangents=True,
        export_yup=True,
        export_animations=False,
    )
    doc = json.loads(target.read_text(encoding="utf8"))
    (mesh,) = doc["meshes"]
    (part,) = mesh["primitives"]
    if blend and doc["materials"][part["material"]].get("alphaMode") != "BLEND":
        raise ValueError(f"Lost transparency on {asset}")
    if (
        not {"NORMAL", "TANGENT", "TEXCOORD_0"} <= part["attributes"].keys()
        or doc["accessors"][part["indices"]]["count"] != 3 * r["triangles"]
    ):
        raise ValueError(asset)
    if (
        not probe
        and doc["asset"]["extensions"]["ASOBO_normal_map_convention"][
            "tangent_space_convention"
        ]
        != "DirectX"
    ):
        raise ValueError("Normal convention")
    paths.append(str(target))
    bpy.context.scene.collection.objects.unlink(obj)
if not probe:
    texturelib(paths)
    for image in (library / "texture").glob("*.png"):
        if not image.with_suffix(".png.xml").is_file():
            raise FileNotFoundError(image)
print("Checked projected meshes", len(paths), "probe", probe)
