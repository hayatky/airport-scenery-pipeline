# SPDX-License-Identifier: GPL-3.0-or-later
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from tools.inspect_asset import inspect

dest = Path(bpy.data.filepath).parent
reports = {
    c.name: inspect([c.name], [], "building", False)
    for c in bpy.data.collections["Ground"].children
}
for level in range(4):
    name = f"P2Portal_LOD{level}"
    reports[name] = inspect(
        [name], [], "building" if not level else f"building_lod{level}", True
    )
(dest / "layers.json").write_text(json.dumps(reports, indent=2))
if not all(v["passed"] for v in reports.values()):
    raise ValueError([k for k, v in reports.items() if not v["passed"]])
