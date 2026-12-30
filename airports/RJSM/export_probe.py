# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender only. Export neutral glTF from the working copy, without saving changes."""

from pathlib import Path

import bpy

blend = Path(bpy.data.filepath)
folder = blend.parent / "probe"
folder.mkdir()
for lod in range(4):
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    col.hide_viewport = False
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for obj in col.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(folder / f"{blend.stem}_LOD{lod}.gltf"),
        export_format="GLTF_SEPARATE",
        use_selection=True,
        export_tangents=True,
    )
