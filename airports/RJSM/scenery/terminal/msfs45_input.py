"""Build the u-entry-b geometry natively with isolated bpy, then check a separate reload."""

import runpy
import shutil
import sys
from pathlib import Path

import bpy

here = Path(__file__).resolve().parent
airport = here.parents[1]
root = airport.parents[1]
mode, src, work = sys.argv[1:4]
profile = sys.argv[4] if len(sys.argv) == 5 else "native45"
if len(sys.argv) > 5 or profile not in ("native45", "ms-next", "ms-fitted"):
    raise ValueError(profile)
src, work = Path(src).resolve(), Path(work).resolve()
raw, dest = work / "raw45", work / profile
model = "RJSM_Terminal.blend"
assert bpy.app.version == (4, 5, 17)
if mode == "base":
    raw.mkdir()
    shutil.copytree(src / "textures", raw / "textures")
    shutil.copy2(src / "lettering.json", raw / "lettering.json")
    sys.argv = ["blender", "--", str(raw)]
    runpy.run_path(str(here / "build.py"), run_name="__main__")
elif mode == "entry":
    bpy.ops.wm.open_mainfile(
        filepath=str(raw / model), load_ui=False, use_scripts=False
    )
    bpy.context.scene.render.engine = "CYCLES"
    if profile != "native45":
        runpy.run_path(str(here / "msfs_lod45.py"))["apply_lods"](profile)
    sys.argv = ["blender", "--", str(dest)]
    runpy.run_path(str(here / "common_entry.py"))
elif mode == "check":
    bpy.ops.wm.open_mainfile(
        filepath=str(dest / model), load_ui=False, use_scripts=False
    )
    assert bpy.context.scene.render.engine == "CYCLES"
    assert all(o.type == "MESH" for o in bpy.context.scene.objects)
    for i in range(4):
        name = f"{i + 1}0_LOD{i}"
        assert name in bpy.context.scene.collection.children
        assert not any(c.name.startswith(name + ".") for c in bpy.data.collections)
    sys.argv = [
        "blender",
        "--",
        "--all-lods",
        "--profile-family",
        "showcase_terminal",
        "--strict-warnings",
        "--output",
        str(dest / "inspect.json"),
    ]
    assert runpy.run_path(str(root / "tools/inspect_asset.py"))["main"]() == 0
    sys.argv = ["blender", "--", str(dest / "structure.json")]
    runpy.run_path(str(here / "structure.py"))
    runpy.run_path(str(airport / "export_probe.py"))
else:
    raise ValueError(mode)
