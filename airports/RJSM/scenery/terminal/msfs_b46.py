"""MSFS comparison only. Protect the existing bridge, with no passenger floor connection."""

import importlib.util
import json
import math
import runpy
import shutil
import sys
from pathlib import Path

import bpy

assert bpy.app.version == (4, 5, 17)
s = Path(__file__).resolve().parent
src, dest = map(Path, sys.argv[-2:])
dest.mkdir()
shutil.copytree(src / "textures", dest / "textures")
shutil.copy2(src / "lettering.json", dest / "lettering.json")
spec = importlib.util.spec_from_file_location("terminal", s / "build.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
box, finish = m.box, m.finish


def adapt(name, tile, x, y, z, w, d, h, *args, **kw):
    if name.startswith(("Link", "Corridor")) or name in {
        "Passage",
        "Trestle",
        "Plinth",
        "Brace",
        "Headstock",
        "DoorReveal",
        "DoorJamb",
        "PortalWest",
        "PortalHeader",
    }:
        return
    if name == "PortalEast":
        return
    a, b = x - w / 2, x + w / 2
    c, e = y - d / 2, y + d / 2
    f, g = z - h / 2, z + h / 2
    if name == "Envelope":
        split(name, tile, a, b, c, e, f, g, L, R)
        rect(name, tile, L, R, c, base, f, g)
        rect(name, tile, L, R, base, e, f, low)
        rect(name, tile, L, R, base, e, high, g)
        return
    if name == "ReclaimRear":
        split(name, tile, a, b, c, e, f, g, L, R)
        rect(name, tile, L, R, c, e, f, low - 0.09)
        return
    if name == "EastReturn":
        return rect(name, tile, a, b, c, 14.765, f, g)
    if name == "GatePartition":
        return
    if name in {"LobbyWall", "Skirting", "RoomBulkhead"}:
        return split(name, tile, a, b, c, e, f, g, 19.86, R + 0.1)
    if name == "ApronBeam":
        return split(name, tile, a, b, c, e, f, g, 19.04, R)
    if name == "AirReturn" and b > L and a < R:
        return
    if (
        name in {"HallMezzanine", "Foundation", "Floor", "FloorSlab", "Carpet"}
        and b > L
        and a < R
    ):
        start = max(c, base)
        if e <= start:
            return box(name, tile, x, y, z, w, d, h, *args, **kw)
        rect(name, tile, a, b, c, start, f, g)
        split(name, tile, a, b, start, e, f, g, L, R)
        rect(name, tile, max(a, L), min(b, R), start, e, f, min(g, low))
        return
    box(name, tile, x, y, z, w, d, h, *args, **kw)


def rect(n, t, a, b, c, e, f, g):
    if min(b - a, e - c, g - f) > 0.004:
        box(n, t, (a + b) / 2, (c + e) / 2, (f + g) / 2, b - a, e - c, g - f)


def split(n, t, a, b, c, e, f, g, lft, rgt):
    rect(n, t, a, min(b, lft), c, e, f, g)
    rect(n, t, max(a, rgt), b, c, e, f, g)


def done(i):
    if i == 3:
        return finish(i)
    # Outer reveal only. The deck and its rear edge remain unconnected.
    near, far = 15.12, 15.20
    hw = p["trim_half"]
    top = p["trim_upper"]
    sill = p["trim_lower"]
    assert low < 3.935 < sill < top < high
    for j, (x0, x1, z0, z1) in enumerate(
        [
            (L, axis(15) - hw, sill, top),
            (axis(15) + hw, R, sill, top),
            (L, R, top, high),
            (L, R, 3.935, sill),
        ]
    ):
        rect("MSBaySeal", 7, x0, x1, near, far, z0, z1)
        if j < 2:
            for v in m.groups["MSBaySeal"][0][-8:]:
                if abs(v.x - axis(15)) < hw + 0.01:
                    v.x += axis(v.y) - axis(15)
    rect("MSBayWest", 0, 19.04, L, 14.765, 15.21, 4.5, 7.33)
    rect("MSBayEast", 0, R, 25, 14.765, 15.21, 4.5, 7.33)
    rect("MSBayTop", 0, L, R, 14.765, 15.21, high, 7.33)
    for a, b in [(19.86, L), (R, R + 0.1)]:
        rect("MSBayScreen", 4, a, b, base, 5.4, 4.5, 7.4085)
        rect("MSBayScreen", 4, a, b, 5.4, 14.765, 4.5, 7.409)
    if i < 2:
        # Close the glass reveal to the side screen without changing glass.
        rect("MSBayCap", 1, 19.72, 19.86, 6.14, 6.1985, 4.5, 7.398)
    # Behind the public lounge. Only a ceiling liner below the reserved volume.
    rect("Baffle", 4, 19.86, R + 0.1, base - 0.12, base, 4.5, 7.4085)
    rect("Liner", 4, L, R, base, 5.40, low - 0.09, low)
    finish(i)


config = Path(sys.argv[1]).resolve()
assert config.is_relative_to(s.parents[1] / "local-only" / "terminal")
p = json.loads(config.read_text())
assert p["purpose"] == "MSFS comparison B" and p["walking_status"] == "pending"
L, R, base, low, high = [
    p[k] for k in ("west", "east", "back", "clear_bottom", "clear_head")
]
assert (
    19.87 < L < 20.1
    and 23.4 < R < 24.6
    and -1.5 < base < 0
    and 3.64 < low < 3.8
    and 7.26 < high < 7.32
)


def axis(y):
    return p["wall_x"] + (y - 15) * math.tan(math.radians(p["yaw_deg"]))


m.box = adapt
m.finish = done
for i in range(4):
    m.build(i)
runpy.run_path(str(s / "msfs_lod45.py"))["apply_lods"]("ms-fitted")
bpy.context.scene.render.engine = "CYCLES"
bpy.context.scene["MSFS_comparison"] = "B46 / walking pending"
bpy.ops.wm.save_as_mainfile(
    filepath=str(dest / "RJSM_Terminal.blend"), relative_remap=False
)

sys.argv = ["blender", "--", str(dest.parent / "entry")]
runpy.run_path(str(s / "common_entry.py"))
