"""XP only. Grade the entrance bays in a fresh copy of the P1 sidewalk."""

import shutil
import sys
from pathlib import Path

import bpy

src = Path(bpy.data.filepath).parent
out = Path(sys.argv[-1]).resolve()
out.mkdir()
shutil.copytree(src / "textures", out / "textures")
for file in ("route.json", "lettering.json"):
    shutil.copy2(src / file, out / file)

join = 0.13 - (-17.70 + 20.864) * 0.0165 / 5.924


def height(y):
    return join + (0.154 - join) * min(1, (y + 17.70) / 2.62)


def obj(key, i):
    return bpy.data.objects[f"RJSM_Terminal_{key}_LOD{i}"]


def change(key, i):
    o = obj(key, i)
    for v in o.data.vertices:
        xyz = v.co + o.location
        yield xyz
        v.co = xyz - o.location
    o.data.update()


for i in range(4):
    for p in change("Walk", i):
        x = abs(p.x)
        # Widen the landing at the last two rows without moving the guide edges.
        if i >= 2 and p.y > -15.081:
            if abs(x - 16.35) < 0.001:
                p.x *= 15.15 / x
            elif abs(x - 16.95) < 0.001:
                p.x *= 17.98 / x
        if abs(x - 18) < 0.001:
            p.x *= 18.15 / x
        if p.z > 0.10 and p.y >= -17.701 and 14.84 < x < 18.16:
            p.z = height(p.y)
    if i < 2:
        # Ramp follows both side mats. Leave the central tactile strip exposed.
        for p in change("Mat", i):
            p.z = height(p.y) + (0.003 if p.z > 0.122 else -0.008)
        # Reuse the old rectangular sill as the lower weather seal of the closed doors.
        for p in change("DoorStep", i):
            center = 16.65 if p.x > 0 else -16.65
            p.x = center + (1.07 if p.x > center else -1.07)
            p.y = -15.13 if p.y < -14.94 else -15.069
            p.z = 0.151 if p.z < 0.14 else 0.182
        for p in change("SlidingRail", i):
            if abs(abs(p.x) - 16.65) < 0.01:
                p.x = 16.65 if p.x > 0 else -16.65
        # Keep 2 mm separation from the terrazzo to avoid a near-coplanar taper.
        if i == 0:
            for p in change("FloorBand", i):
                if p.y < -14.93 and 15 < abs(p.x) < 18 and p.z > 0.155:
                    p.z = 0.156
    if i == 2:
        floor = obj("Terrazzo", 1).copy()
        floor.data = floor.data.copy()
        floor.name = floor.data.name = "RJSM_Terminal_Terrazzo_LOD2"
        bpy.data.collections["30_LOD2"].objects.link(floor)

bpy.ops.wm.save_as_mainfile(
    filepath=str(out / "RJSM_Terminal.blend"), relative_remap=False
)
