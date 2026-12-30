"""MSFS local diagnostic only. No custom bridge or normal production input."""

import importlib.util
import shutil
import sys
from pathlib import Path

import bpy

assert bpy.app.version == (4, 5, 17)
source, dest = sys.argv[-2:]
source, dest = Path(source), Path(dest)
dest.mkdir()
shutil.copytree(source / "textures", dest / "textures")
shutil.copy2(source / "lettering.json", dest / "lettering.json")
spec = importlib.util.spec_from_file_location(
    "terminal", Path(__file__).with_name("build.py")
)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
box, finish = m.box, m.finish


def bridge(key):
    return key.startswith(("Link", "Corridor")) or key in {
        "Passage",
        "Trestle",
        "Plinth",
        "Brace",
        "Headstock",
    }


def adapt(name, *args, **kw):
    if bridge(name) or name in {"DoorReveal", "DoorJamb", "PortalWest", "PortalHeader"}:
        return
    if name == "PortalEast":
        box("SurveyClosure", 0, 21.825, 15, 5.92, 6.35, 0.42, 2.84)
        return
    box(name, *args, **kw)


def conclude(level):
    if level < 3:
        for x in range(10, 26):
            major = x % 5 == 0
            if level == 2 and not major:
                continue
            size = 0.19 if major else 0.095
            box("GaugeX", 7, x, 15.26, 7.89, size, 0.065, 0.72 if major else 0.35)
            for y in (16, 20) if x < 25 else ():
                box("GaugeCanopy", 7, x, y, 3.97, size, 0.98 if major else 0.42, 0.055)
        for i in range(7):
            box(
                "GaugeZ",
                7,
                24.5,
                15.24,
                4.5 + i * 0.5,
                0.68 if i % 2 == 0 else 0.35,
                0.075,
                0.082,
            )
    finish(level)


m.box = adapt
m.finish = conclude
for level in range(4):
    m.build(level)
    col = bpy.data.collections[f"{(level + 1) * 10}_LOD{level}"]
    assert not any(
        bridge(o.name.removeprefix("RJSM_Terminal_").split("_LOD")[0])
        for o in col.objects
    )
    assert max(o.location.y + v.co.y for o in col.objects for v in o.data.vertices) < 22
bpy.context.scene.render.engine = "CYCLES"
bpy.ops.wm.save_as_mainfile(
    filepath=str(dest / "RJSM_Terminal.blend"), relative_remap=False
)
