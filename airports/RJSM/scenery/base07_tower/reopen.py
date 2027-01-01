# SPDX-License-Identifier: GPL-3.0-or-later
import json
import re
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from tools.bundle_inputs import validate_manifest
from tools.inspect_asset import inspect

root = Path(sys.argv[-1]).resolve()
src = root / "RJSM_B07SMainTower/RJSM_B07SMainTower.blend"
validate_manifest(json.loads((src.parent / "manifest.json").read_text()), "RJSM")
assert not re.search(
    rb"/Users/|/Volumes/|/private/|/tmp/|[A-Za-z]:[\\/]Users[\\/]", src.read_bytes()
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=True, use_scripts=False)
assert not bpy.data.libraries and not bpy.data.texts
assert len(bpy.data.images) == 5
for im in bpy.data.images:
    assert (
        not im.packed_file
        and im.filepath.startswith("//textures/")
        and im.users
        and tuple(im.size) == (1024, 1024)
    )
for screen in bpy.data.screens:
    for area in screen.areas:
        for sp in area.spaces:
            if sp.type == "FILE_BROWSER" and sp.params:
                assert sp.params.directory in (b"", b"//")
for i in range(4):
    col = f"{i + 1}0_LOD{i}"
    report = inspect([col], [], "building" if not i else f"building_lod{i}", True)
    assert report["passed"]
    vs = [
        o.matrix_basis @ v.co
        for o in bpy.data.collections[col].objects
        for v in o.data.vertices
    ]
    print(
        col,
        "min/max z",
        min(v.z for v in vs),
        max(v.z for v in vs),
        "max radius",
        max(v.xy.length for v in vs),
    )
