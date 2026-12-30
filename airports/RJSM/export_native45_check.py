# SPDX-License-Identifier: GPL-3.0-or-later
"""Run after loading the native45 input, before enabling the MSFS exporter."""

import hashlib
from pathlib import Path

import bpy

print(
    "Loaded",
    bpy.app.version_string,
    bpy.data.version,
    bpy.context.scene.render.engine,
    flush=True,
)
print("Add-ons", list(bpy.context.preferences.addons.keys()), flush=True)
print(
    "Collections", [(c.name, len(c.objects)) for c in bpy.data.collections], flush=True
)
if (
    bpy.app.version[:2] != (4, 5)
    or bpy.data.version[:2] != (4, 5)
    or bpy.context.scene.render.engine != "CYCLES"
):
    raise RuntimeError("Expected Blender 4.5 and native 4.5 Cycles input")
root = Path(bpy.data.filepath).parent
with Path(bpy.data.filepath).open("rb") as stream:
    checksum = hashlib.file_digest(stream, "sha256").hexdigest()
variants = {
    "c33fa3075eefc3ce80c4093cc105cb9a3c38fb7181af4b1db9d42bd69b84b59d": (
        "native45",
        104,
        4926,
    ),
    "40288b0b347a952367bebddc3be2dd706e9c76a46092a2a6f166c980e10c7d2f": (
        "ms-fitted",
        107,
        4998,
    ),
}
if checksum not in variants:
    raise RuntimeError("Unexpected source blend")
variant, objects2, triangles2 = variants[checksum]
for i, count in enumerate((489, 370, objects2, 20)):
    name = f"{i + 1}0_LOD{i}"
    matches = [c for c in bpy.data.collections if c.name.split(".")[0] == name]
    if len(matches) != 1 or matches[0].name != name or len(matches[0].objects) != count:
        raise RuntimeError(f"Unexpected collection {name}")
    objects = matches[0].objects
    if not any(
        o.name.startswith(("RJSM_Terminal_LinkRoof_", "RJSM_Terminal_Passage_"))
        for o in objects
    ):
        raise RuntimeError(f"No fixed link in {name}")
    if any(o.type != "MESH" or not o.data.polygons for o in objects):
        raise RuntimeError(f"Unexpected geometry in {name}")
    if (
        sum(len(o.data.loop_triangles) for o in objects)
        != (113062, 34030, triangles2, 594)[i]
    ):
        raise RuntimeError(f"Unexpected triangle count in {name}")
if any("Gauge" in o.name or "SurveyClosure" in o.name for o in bpy.data.objects):
    raise RuntimeError("Measurement geometry")
paths = set()
for im in bpy.data.images:
    if im.source != "FILE":
        continue
    path = Path(bpy.path.abspath(im.filepath)).resolve()
    if (
        not im.filepath.startswith("//")
        or path.parent != (root / "textures").resolve()
        or not path.is_file()
    ):
        raise RuntimeError(f"Missing or non-local texture {im.filepath}")
    paths.add(path)
if len(paths) != 10 or {
    m.name for m in bpy.data.materials if m.users and m.name.startswith("M_RJSM_")
} != {"M_RJSM_Terminal_Trim", "M_RJSM_Terminal_Glass"}:
    raise RuntimeError("Check materials and texture references")
print("PASS", variant, "source", flush=True)
