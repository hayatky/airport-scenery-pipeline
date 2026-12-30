"""Local MSFS fixed-bridge interface. Synthetic checks never save a model."""

import importlib.util
import json
import math
import runpy
import shutil
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

here = Path(__file__).resolve().parent
airport = here.parents[1]
mode, config, source, out = sys.argv[1:5]
profile = sys.argv[5] if len(sys.argv) == 6 else "native45"
if len(sys.argv) > 6 or profile not in ("native45", "ms-next", "ms-fitted"):
    raise ValueError(profile)
config, source, out = (Path(x).resolve() for x in (config, source, out))
if bpy.app.version != (4, 5, 17) or mode not in {"test", "measured"}:
    raise ValueError("Expected isolated bpy 4.5.17 and test or measured mode")
if (
    not config.is_relative_to(airport / "local-only" / "terminal")
    or not out.is_relative_to(airport / "work" / "terminal")
    or out.exists()
):
    raise ValueError(
        "Use local-only/terminal input and a new work/terminal destination"
    )
p = json.loads(config.read_text())
if p["status"] != mode or p["sim"] != "MSFS" or p["fixed_bridge_present"] is not True:
    raise ValueError("Wrong platform, observation status or missing fixed bridge")
if mode == "measured" and not (
    isinstance(p.get("evidence"), str) and p["evidence"].strip()
):
    raise ValueError("Measurement record required")
cx, z, width, height, depth = [
    p[k] for k in ("center_x_m", "floor_z_m", "width_m", "height_m", "intrusion_m")
]
if not all(
    type(v) in (int, float) and math.isfinite(v) for v in (cx, z, width, height, depth)
):
    raise ValueError("Finite metre values required")
left, right = cx - width / 2, cx + width / 2
front = 15.21
rear = front - depth
if not (
    width > 0
    and height > 0
    and 18.65 < left < right < 25
    and z + height < 7.33
    and 0 <= depth < 9.81
):
    raise ValueError("Opening exceeds the available bay or depth")
if abs(z - 4.5) > 1e-6:
    raise ValueError(
        "Deck elevation differs from the lounge. Design a measured transition first."
    )


def bridge(key):
    return key.startswith(("Link", "Corridor")) or key in {
        "Passage",
        "Trestle",
        "Plinth",
        "Brace",
        "Headstock",
    }


def adapt(name, tile, x, y, h0, w, d, h, *args, **kw):
    if bridge(name) or name in {"DoorReveal", "DoorJamb", "PortalWest", "PortalHeader"}:
        return
    if name == "ApronBeam" and x + w / 2 > left:
        start = x - w / 2
        w = left - start
        x = (left + start) / 2
    if name == "PortalEast":
        box("MeasuredWest", 0, (18.65 + left) / 2, 15, 5.92, left - 18.65, 0.42, 2.84)
        box("MeasuredEast", 0, (right + 25) / 2, 15, 5.92, 25 - right, 0.42, 2.84)
        box(
            "MeasuredHead",
            0,
            cx,
            15,
            (z + height + 7.34) / 2,
            width,
            0.42,
            7.34 - z - height,
        )
        return
    if name in {"Floor", "Carpet"} and rear < 15:
        a, b = x - w / 2, x + w / 2
        c, e = y - d / 2, y + d / 2
        if a < right and b > left and e > rear:
            # Recess only the finish where the fixed bridge supplies the deck.
            for u, v, s, t in (
                (a, min(left, b), c, e),
                (max(right, a), b, c, e),
                (max(a, left), min(b, right), c, rear),
            ):
                if v - u > 1e-6 and t - s > 1e-6:
                    box(name, tile, (u + v) / 2, (s + t) / 2, h0, v - u, t - s, h)
            return
    box(name, tile, x, y, h0, w, d, h, *args, **kw)


def validate(i):
    objects = bpy.data.collections[f"{(i + 1) * 10}_LOD{i}"].objects
    obstacles = []
    cuts = {}
    for o in objects:
        key = o.name.removeprefix("RJSM_Terminal_").split("_LOD")[0]
        if bridge(key) or key.startswith("Gauge") or key == "SurveyClosure":
            raise ValueError(key)
        bounds = np.array(o.bound_box) + np.array(o.location)
        lo, hi = bounds.min(0), bounds.max(0)
        if key.startswith("Measured"):
            cuts[key] = [lo, hi]
        if i == 3:
            continue
        low = np.array(
            [
                left,
                min(rear, 14.79),
                z - 0.001 if key in {"Floor", "Carpet"} and rear < 15 else z,
            ]
        )
        if key in {"Floor", "Carpet"}:
            low[1] = rear
        high = np.array([right, front, z + height])
        if np.any(lo >= high - 1e-5) or np.any(hi <= low + 1e-5):
            continue
        verts = np.array([v.co[:] for v in o.data.vertices]) + np.array(o.location)
        tri = verts[np.array([f.vertices[:] for f in o.data.loop_triangles])]
        if np.any(
            np.all((tri.min(1) < high - 1e-5) & (tri.max(1) > low + 1e-5), axis=1)
        ):
            obstacles.append(key)
    if obstacles:
        raise ValueError(f"LOD{i} interference: {obstacles}")
    if i < 3:
        actual = [
            cuts["MeasuredWest"][1][0],
            cuts["MeasuredEast"][0][0],
            cuts["MeasuredHead"][0][2],
        ]
        if not np.allclose(actual, [left, right, z + height], rtol=0, atol=1e-5):
            raise ValueError("Opening mismatch")
    print("clear", i, len(objects))


with tempfile.TemporaryDirectory(dir=out.parent) as temp:
    scratch = Path(temp)
    shutil.copytree(source / "textures", scratch / "textures")
    shutil.copy2(source / "lettering.json", scratch / "lettering.json")
    sys.argv = ["blender", "--", temp]
    spec = importlib.util.spec_from_file_location("terminal", here / "build.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    box = m.box
    m.box = adapt
    for level in range(4):
        m.build(level)
        bpy.context.view_layer.update()
    if profile != "native45":
        runpy.run_path(str(here / "msfs_lod45.py"))["apply_lods"](profile)
    for level in range(4):
        validate(level)
    if mode == "measured":
        bpy.context.scene.render.engine = "CYCLES"
        bpy.ops.wm.save_as_mainfile(
            filepath=str(scratch / "RJSM_Terminal.blend"), relative_remap=False
        )
        sys.argv = ["blender", "--", str(out)]
        runpy.run_path(str(here / "common_entry.py"))
