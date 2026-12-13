# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the saved editable source on a private copy with its own atlas."""

import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import ASSET, export

work = Path(bpy.data.filepath).parent
path = work / f"{ASSET}.blend"


def measure():
    jambs = bpy.data.objects[f"{ASSET}_Jambs_LOD0"].data.vertices
    radar = bpy.data.objects[f"{ASSET}_RadarEast_LOD0"].data.vertices
    return [abs(jambs[2].co.x - jambs[1].co.x), min(v.co.x for v in radar)]


before = measure()
jambs = bpy.data.objects[f"{ASSET}_Jambs_LOD0"].data.vertices
for v in list(jambs)[:8]:
    v.co.x += 0.02 if v.index % 4 in (0, 1) else -0.02
for v in bpy.data.objects[f"{ASSET}_RadarEast_LOD0"].data.vertices:
    v.co.x += 0.4
bpy.ops.wm.save_as_mainfile(filepath=str(path))
bpy.ops.wm.open_mainfile(filepath=str(path))
after = measure()
if abs(after[0] - before[0] - 0.04) > 1e-5 or abs(after[1] - before[1] - 0.4) > 1e-5:
    raise ValueError((before, after))
(work / "gltf").mkdir()
export(work, 0)
(work / "edit.json").write_text(
    json.dumps(
        dict(
            jamb_width_m=[before[0], after[0]],
            radar_min_x_m=[before[1], after[1]],
            band_rgb=[87, 115, 139],
        ),
        indent=2,
    )
)
