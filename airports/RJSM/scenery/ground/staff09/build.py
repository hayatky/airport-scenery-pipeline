# SPDX-License-Identifier: GPL-3.0-or-later
"""Reuse each existing material graph and update only the strip's image slots."""

import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from airports.RJSM.scenery.ground.verify import check_model

base, out = map(lambda p: Path(p).resolve(), sys.argv[-2:])
folder = out / "msfs"
for row in json.loads((folder / "projected.json").read_text())[:2]:
    name = row["name"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(base / "projected" / "StaffLot_asphalt.glb"))
    (obj,) = bpy.context.selected_objects
    mat = obj.data.materials[0]
    if row["material"] == "staff09":
        for node in mat.node_tree.nodes:
            if node.type == "TEX_IMAGE":
                suffix = Path(node.image.name).stem.split("_")[-1]
                suffix = {"Normal": "NORM", "Roughness": "COMP", "BaseColor": "ALBD"}[
                    suffix
                ]
                image = bpy.data.images.load(
                    str(folder / "maps" / f"RJSM_A01_staff09_{suffix}.png"),
                    check_existing=True,
                )
                image.colorspace_settings.name = node.image.colorspace_settings.name
                node.image = image
    tris = json.loads((out / (name + ".json")).read_text())
    coords = {}
    faces = [
        tuple(coords.setdefault(tuple(v), len(coords)) for v in tri) for tri in tris
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x, y, 0) for x, y, _, _ in coords], [], faces)
    mesh.update()
    assert not mesh.validate() and all(p.normal.z > 0.999 for p in mesh.polygons)
    uv = mesh.uv_layers.new(name="UVMap")
    data = list(coords)
    for loop in mesh.loops:
        uv.data[loop.index].uv = data[loop.vertex_index][2:]
    mesh.materials.append(mat)
    obj.data = mesh
    dest = folder / "projected" / f"{name}.glb"
    assert not dest.exists()
    bpy.ops.export_scene.gltf(
        filepath=str(dest),
        export_format="GLB",
        use_selection=True,
        export_tangents=True,
    )
    assert check_model(dest, len(tris)) == (row["triangles"], row["vertices"])
