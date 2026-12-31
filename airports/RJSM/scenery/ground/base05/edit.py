# SPDX-License-Identifier: GPL-3.0-or-later
"""Save and reload a disposable width, offset and texture edit."""

import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from tools.inspect_asset import inspect

root = Path(bpy.data.filepath).parent


def check():
    for image in bpy.data.images:
        if image.source == "FILE":
            assert image.filepath.startswith("//")
            actual = Path(bpy.path.abspath(image.filepath)).resolve()
            assert actual.is_relative_to(root) and actual.is_file()
    report = inspect(["SouthTone"], [], "building", False)
    assert report["passed"]
    return report


check()
ob = bpy.data.objects["SouthTone"]
for v in ob.data.vertices:
    v.co.x *= 0.875
    v.co.y += 1
ob.data.update()
im = next(i for i in bpy.data.images if i.name.endswith("BaseColor.png"))
n = (512 * 256 + 256) * 4
im.pixels[n : n + 3] = [0.0, 1.0, 0.0]
im.save()
file = root / "modified.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(file))
bpy.ops.wm.open_mainfile(filepath=str(file))
ob = bpy.data.objects["SouthTone"]
assert ob.dimensions.x == 49 and min(v.co.y for v in ob.data.vertices) == 56
im = next(i for i in bpy.data.images if i.name.endswith("BaseColor.png"))
assert list(im.pixels[n : n + 3]) == [0, 1, 0]
(root / "edited.json").write_text(json.dumps(check(), indent=2))
bpy.ops.export_scene.gltf(
    filepath=str(root / "check.gltf"),
    export_format="GLTF_SEPARATE",
    export_tangents=True,
)
