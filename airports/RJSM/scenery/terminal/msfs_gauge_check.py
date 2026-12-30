"""Read back a local MSFS gauge with strict LOD naming and no fixed bridge."""

import runpy
import sys
from pathlib import Path

import bpy

here = Path(__file__).resolve().parent
airport = here.parents[1]
root = airport.parents[1]
dest = Path(sys.argv[-1])
model = "RJSM_Terminal.blend"
assert bpy.app.version == (4, 5, 17)
bpy.ops.wm.open_mainfile(filepath=str(dest / model), load_ui=False, use_scripts=False)
assert bpy.context.scene.render.engine == "CYCLES"
assert all(o.type == "MESH" for o in bpy.context.scene.objects)
for i in range(4):
    name = f"{i + 1}0_LOD{i}"
    assert name in bpy.context.scene.collection.children
    assert not any(c.name.startswith(name + ".") for c in bpy.data.collections)
    keys = {
        o.name.removeprefix("RJSM_Terminal_").split("_LOD")[0]: o
        for o in bpy.data.collections[name].objects
    }
    assert not any(
        k.startswith(("Link", "Corridor"))
        or k in {"Passage", "Trestle", "Plinth", "Brace", "Headstock"}
        for k in keys
    )
    marks = {"GaugeX", "GaugeCanopy", "GaugeZ", "SurveyClosure"}
    if i < 3:
        assert marks <= keys.keys()
        assert [len(keys[k].data.vertices) // 8 for k in sorted(marks)] == (
            [30, 16, 7, 1] if i < 2 else [6, 4, 7, 1]
        )
    else:
        assert marks.isdisjoint(keys)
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
