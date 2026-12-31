# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the repository inspector with the same bpy version used to build."""

import runpy
import sys
from pathlib import Path

import bpy

target = Path(sys.argv[1])
if target.exists() or target.is_symlink():
    raise FileExistsError(target)
bpy.ops.wm.open_mainfile(
    filepath=str(target.with_suffix(".raw.blend")), load_ui=False, use_scripts=False
)
# Blender retains the unused tail of some fixed-size path buffers.
for screen in bpy.data.screens:
    for area in screen.areas:
        for space in area.spaces:
            if space.type == "FILE_BROWSER" and space.params:
                space.params.directory = b"_" * 1022
                space.params.directory = b"//"
for image in bpy.data.images:
    relative = image.filepath
    image.filepath_raw = "_" * 1022
    image.filepath_raw = relative
for scene in bpy.data.scenes:
    scene.render.filepath = "//renders/"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1], relative_remap=False, compress=False)
bpy.ops.wm.open_mainfile(filepath=sys.argv[1], load_ui=False, use_scripts=False)
runpy.run_path(
    str(Path(__file__).resolve().parents[5] / "tools/inspect_asset.py"),
    run_name="__main__",
)
