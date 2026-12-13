# SPDX-License-Identifier: GPL-3.0-or-later
"""Report original mesh topology, before modifiers, by airport section."""

from collections import Counter
import json
from pathlib import Path
import sys
import bpy

output = Path(sys.argv[sys.argv.index("--") + 1])
sections = {}
for c in sorted(bpy.context.scene.collection.children, key=lambda item: item.name):
    group = c.name[:2]
    if group in sections:
        raise ValueError(c.name)
    counts = Counter(o.data for o in c.objects if o.type == "MESH")
    if not counts:
        continue
    triangles = {m: len(m.loops) - 2 * len(m.polygons) for m in counts}
    sections[group] = {
        "label": c.name.split(" | ", 1)[1],
        "instances": sum(counts.values()),
        "meshes": len(counts),
        "meshes_without_uv": sum(not m.uv_layers for m in counts),
        "triangles": sum(triangles[m] * n for m, n in counts.items()),
        "materials": sorted({mat.name for m in counts for mat in m.materials if mat}),
    }
with output.open("x", encoding="utf-8") as fp:
    json.dump(sections, fp, indent=2, ensure_ascii=False)
    fp.write("\n")
