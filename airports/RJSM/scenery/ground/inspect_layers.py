# SPDX-License-Identifier: GPL-3.0-or-later
"""Inspect independent projected layers after reopening the saved source."""

import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from tools.inspect_asset import inspect

dest = Path(bpy.data.filepath).parent
reports = {
    c.name: inspect([c.name], [], "building", False)
    for c in [
        *bpy.data.collections["Ground"].children,
        bpy.data.collections["Furniture"],
    ]
}
for col in bpy.data.collections:
    if col.name.startswith("Street_"):
        level = int(col.name[-1])
        profile = f"building_lod{level}" if level else "building"
        reports[col.name] = inspect([col.name], [], profile, False)
(dest / "layers.json").write_text(json.dumps(reports, indent=2))
if not all(r["passed"] for r in reports.values()):
    raise ValueError([key for key, r in reports.items() if not r["passed"]])
