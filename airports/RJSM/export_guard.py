# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender preflight for ordinary RJSM output, including hidden LODs."""

import sys

import bpy

names = [o.name for o in bpy.data.objects]
if any("Gauge" in n or "SurveyClosure" in n for n in names):
    raise ValueError("Measurement-only geometry in normal output")
if "--" in sys.argv:
    mode = sys.argv[sys.argv.index("--") + 1 :]
    if mode in (["xp"], ["msfs"]):
        for i in range(4):
            objects = bpy.data.collections[f"{i + 1}0_LOD{i}"].objects
            link = any(
                o.name.startswith(("RJSM_Terminal_LinkRoof_", "RJSM_Terminal_Passage_"))
                for o in objects
            )
            if link != (mode == ["msfs"]):
                raise ValueError(f"Wrong terminal variant at LOD{i}")
