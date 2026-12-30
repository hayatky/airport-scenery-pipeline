"""Optional departure-room luminaire layout for an unmodified u-family model."""

import shutil
import sys
from pathlib import Path

import bpy

import bmesh  # isort: skip  # bpy registers this module in the standalone Python runtime.
from mathutils import Vector

target = sys.argv[-3]
src, dst = map(Path, sys.argv[-2:])
if target not in ("xp", "msfs"):
    raise ValueError("Expected xp or msfs")
if target == "msfs" and bpy.app.version != (4, 5, 17):
    raise ValueError("Expected bpy 4.5.17")
file = "RJSM_Terminal.blend"
if dst.exists():
    raise FileExistsError(dst)
bpy.ops.wm.open_mainfile(filepath=str(src / file), load_ui=False, use_scripts=False)
if any("Gauge" in o.name for o in bpy.data.objects):
    raise ValueError("Do not alter the gauge")
if ("RJSM_Terminal_XPClosure_LOD0" in bpy.data.objects) != (target == "xp"):
    raise ValueError("Input does not match requested simulator")
# Keep any omitted fixtures at the bridge opening omitted. Only move existing
# bodies and diffusers. The third row intersects the rear bulkhead.
for lod in (0, 1):
    for key, width, length, z, thickness in [
        ("Recesses", 0.218, 2.26, 7.403, 0.012),
        ("Diffusers", 0.196, 2.224, 7.393, 0.008),
    ]:
        obj = bpy.data.objects[f"RJSM_Terminal_{key}_LOD{lod}"]
        mesh = obj.data
        assert len(mesh.vertices) % 8 == 0
        remove = []
        for j in range(0, len(mesh.vertices), 8):
            block = mesh.vertices[j : j + 8]
            c = sum((v.co for v in block), Vector()) / 8 + obj.location
            row = round((13.30 - c.y) / 3.08)
            if row not in (0, 1, 2) or abs(c.y - (13.30 - 3.08 * row)) > 0.001:
                raise ValueError("Unexpected luminaire layout")
            if row == 2:
                remove.extend(range(j, j + 8))
                continue
            target = Vector((c.x, (12.72, 8.81)[row], z))
            for v in block:
                offset = v.co + obj.location - c
                v.co = (
                    target
                    + Vector(
                        [
                            s / 2 if q > 0 else -s / 2
                            for s, q in zip(
                                (width, length, thickness), offset, strict=True
                            )
                        ]
                    )
                    - obj.location
                )
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[k] for k in remove], context="VERTS")
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
dst.mkdir()
shutil.copytree(src / "textures", dst / "textures")
shutil.copy2(src / "lettering.json", dst / "lettering.json")
bpy.ops.wm.save_as_mainfile(filepath=str(dst / file), relative_remap=False)
