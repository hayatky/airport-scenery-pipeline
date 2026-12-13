# SPDX-License-Identifier: GPL-3.0-or-later
"""Export the four smoke collections using XPlane2Blender in background mode."""

import json
import sys
from pathlib import Path

import bpy
from io_xplane2blender.xplane_helpers import logger
from io_xplane2blender.xplane_types.xplane_file import createFileFromBlenderRootObject

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_obj import BOUNDS, validate

work = Path(bpy.data.filepath).parent
asset = Path(bpy.data.filepath).stem
package = work / "xplane12/Custom Scenery" / asset
placement = json.loads((work / "xplane12/placement.json").read_text())
obj = package / placement["obj"]
normal = next(obj.parent.glob("*_NML.png"))
base = normal.name.removesuffix("_NML.png")
scene = bpy.context.scene
scene.xplane.version = "1200"
root = bpy.data.collections.new(asset)
scene.collection.children.link(root)
root.xplane.is_exportable_collection = True
layer = root.xplane.layer
layer.name = str(obj)
layer.export_type = "scenery"
layer.texture = str(obj.parent / f"{base}.png")
layer.texture_normal = str(normal)
layer.texture_lit = str(obj.parent / f"{base}_LIT.png")
layer.normal_metalness = True
layer.lods = "4"
bounds = BOUNDS
for i in range(4):
    layer.lod[i].near = bounds[i]
    layer.lod[i].far = bounds[i + 1]
    name = f"{i + 1}0_LOD{i}"
    col = bpy.data.collections.get(name) or bpy.data.collections[name + ".000"]
    col.hide_viewport = col.hide_render = False
    for mesh in col.objects:
        root.objects.link(mesh)
        props = mesh.xplane
        props.override_lods = True
        props.lod = tuple(i == j for j in range(4))
        props.override_weight = True
        props.weight = 100 if mesh.active_material.name.endswith("_Glass") else 0
bpy.context.view_layer.update()
data = createFileFromBlenderRootObject(root, bpy.context.view_layer).write()
if not data or logger.findErrors():
    raise RuntimeError(logger.findErrors())
print("Validated triangles:", validate(data, obj.parent, base))
obj.write_text(data, encoding="utf-8")
