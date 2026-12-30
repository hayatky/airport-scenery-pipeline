"""Common terminal. Preserve the F02 crossings and bridge."""

import shutil
import sys
from pathlib import Path

import bpy

src = Path(bpy.data.filepath).parent
out = Path(sys.argv[-1]).resolve()
out.mkdir()
shutil.copytree(src / "textures", out / "textures")
for file in ("lettering.json",):
    shutil.copy2(src / file, out / file)

join = 0.13 - (-17.18 + 20.864) * 0.0165 / 5.924


def height(y):
    return join + (0.154 - join) * min(1, (y + 17.18) / 2.10)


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
        if p.y >= -17.181:
            # Only adjust the inland grid, outside the tactile strip.
            if i < 3:
                for before, after in ((15.45, 15.15), (17.85, 18.12), (18, 18.3)):
                    if abs(x - before) < 0.001:
                        p.x *= after / x
            if p.z > 0.10 and 15.44 < x < 17.86:
                p.z = height(p.y)
    if i < 2:
        # Shift both posts of the first east queue boundary and turn its belt.
        for key in (
            ["QueueStand", "QueueBase", "QueueCollar", "QueueHead"]
            if i == 0
            else ["QueueStand", "QueueStandFoot"]
        ):
            for p in change(key, i):
                if abs(p.x + 15.87) < 0.20:
                    p.x += 0.33
        for p in change("QueueRibbon", i):
            if abs(abs(p.x + 17.14) - 1.27) < 0.001 and abs(p.y + 10.94) < 0.011:
                p.x, p.y = -15.54 - (p.y + 10.94), -10.125 + (p.x + 17.14) * 1.63 / 2.54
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
