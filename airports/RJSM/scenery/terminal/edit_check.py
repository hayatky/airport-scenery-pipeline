"""Exercise editability in an isolated copy and verify a separate reload."""

import json
import sys
from pathlib import Path

import bpy

root = Path(bpy.data.filepath).parent
state = root / "expected.json"
assert root.name.startswith("edit-")
for image in bpy.data.images:
    if image.source == "FILE":
        assert image.filepath.startswith("//")
        path = Path(bpy.path.abspath(image.filepath)).resolve()
        assert path.is_relative_to(root) and path.is_file()


def obj(name):
    return bpy.data.objects[f"RJSM_Terminal_{name}_LOD0"]


def values():
    return [
        obj("Jambs").dimensions.y,
        obj("Letters2I").location.z,
        obj("Fascia").data.uv_layers.active.data[0].uv.x,
    ]


if sys.argv[-1] == "write":
    assert not state.exists()
    before = values()
    for v in obj("Jambs").data.vertices:
        v.co.y *= 1.2
    obj("Jambs").data.update()
    obj("Letters2I").location.z += 0.25
    for v in obj("Fascia").data.uv_layers.active.data:
        v.uv.x += 0.25
    bpy.context.view_layer.update()
    state.write_text(
        json.dumps(
            {
                "before": before,
                "expected": [before[0] * 1.2, before[1] + 0.25, before[2] + 0.25],
            }
        )
    )
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
else:
    assert all(
        abs(a - b) < 1e-5
        for a, b in zip(
            values(), json.loads(state.read_text())["expected"], strict=True
        )
    )
    print("Edit reload verified", values())
