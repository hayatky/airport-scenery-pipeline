"""Inspect a fresh read and export neutral geometry for the lighting comparison."""

import runpy
import sys
from pathlib import Path

import bpy

here = Path(__file__).resolve().parent
airport = here.parents[1]
out = Path(sys.argv[-1])
bpy.ops.wm.open_mainfile(
    filepath=str(out / "RJSM_Terminal.blend"), load_ui=False, use_scripts=False
)
sys.argv = [
    "blender",
    "--",
    "--all-lods",
    "--profile-family",
    "showcase_terminal",
    "--strict-warnings",
    "--output",
    str(out / "inspect.json"),
]
assert runpy.run_path(str(airport.parents[1] / "tools/inspect_asset.py"))["main"]() == 0
sys.argv = ["blender", "--", str(out / "structure.json")]
runpy.run_path(str(here / "structure.py"))
runpy.run_path(str(airport / "export_probe.py"))
