# SPDX-License-Identifier: GPL-3.0-or-later
"""Write a four-LOD gate OBJ8 from the saved projection source."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from targets.xplane12.check_obj import BOUNDS, validate

folder = Path(sys.argv[-1])
table = {}
indices = []
draw = []
counts = []
for i in range(4):
    obj = bpy.data.objects[f"P2Portal_LOD{i}"]
    assert obj.matrix_world.is_identity and not obj.modifiers
    mesh = obj.data
    mesh.calc_loop_triangles()
    count = len(mesh.loop_triangles)
    counts.append((count, 0))
    draw.extend(
        [f"ATTR_LOD {BOUNDS[i]} {BOUNDS[i + 1]}", f"TRIS {len(indices)} {3 * count}"]
    )
    for tri in mesh.loop_triangles:
        for k in reversed(tri.loops):
            x, y, z = mesh.vertices[mesh.loops[k].vertex_index].co
            nx, ny, nz = mesh.corner_normals[k].vector
            u, v = mesh.uv_layers.active.data[k].uv
            indices.append(table.setdefault((x, z, -y, nx, nz, -ny, u, v), len(table)))
lines = [
    "I",
    "800",
    "OBJ",
    "TEXTURE Portal.png",
    "TEXTURE_NORMAL Portal_NML.png",
    "TEXTURE_LIT Portal_LIT.png",
    "NORMAL_METALNESS",
    "GLOBAL_specular 1.0",
    f"POINT_COUNTS {len(table)} 0 0 {len(indices)}",
]
lines.extend("VT " + " ".join(f"{v:.8f}" for v in row) for row in table)
lines.extend(f"IDX {i}" for i in indices)
text = "\n".join(lines + draw) + "\n"
validate(text, folder, "Portal", expected=counts, part="P2Portal")
dist = [0, 45, 110, 260, 800]
for i in range(4):
    text = text.replace(draw[2 * i] + "\n", f"ATTR_LOD {dist[i]} {dist[i + 1]}\n")
(folder / "P2Portal.obj").write_text(text, encoding="ascii")
