"""XP-only east and road returns, within the existing sidewalk footprint."""

import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Vector

src = Path(bpy.data.filepath).parent
dst = Path(sys.argv[-1])
assert any("XPSleeve" in o.name for o in bpy.data.objects)
dst.mkdir()
shutil.copytree(src / "textures", dst / "textures")
shutil.copy2(src / "lettering.json", dst / "lettering.json")


def extend(ob):
    old = ob.data
    v = [p.co + ob.location for p in old.vertices]
    center = next(
        j
        for j, p in enumerate(v)
        if abs(p.x) < 0.001 and p.z < 0 and abs(p.y + 17.9) < 0.001
    )
    sides = []
    uv = []

    def face(ids):
        sides.append(ids)
        uv.extend([(0.51, 0.20), (0.51, 0.24), (0.55, 0.24), (0.55, 0.20)][: len(ids)])

    def cap(ids):
        # Downward facing. Each polygon is convex with collinear perimeter points.
        while len(ids) > 2:
            options = []
            for idx, m in enumerate(ids):
                prev, n = ids[idx - 1], ids[(idx + 1) % len(ids)]
                area = (v[m] - v[prev]).cross(v[n] - v[prev]).z
                if area > 1e-6:
                    options.append((area, idx, (prev, n, m)))
            _, idx, tri = min(options)
            face(tri)
            ids.pop(idx)

    top = {}
    for f in old.polygons:
        ids = list(f.vertices)
        if max(ids) < center:
            sides.append(ids)
            uv.extend([old.uv_layers.active.data[j].uv[:] for j in f.loop_indices])
        elif center not in ids:
            top[ids[1]] = ids[0]
    border = list(range(center + 1, len(v)))
    assert sorted(top) == border
    sw = border[0]
    se = next(q for q in border if v[q].x > 32.99)
    ne = max(q for q in border if v[q].x > 32.99)
    assert abs(v[sw].y + 20.864) < 0.0001
    # Reuse two nearly coincident lower subdivisions and the old fan centre.
    # The upper tactile and mat grid is left intact.
    spare = [q for q in border if se < q < ne and round(v[q].y, 2) in (-18.30, -17.85)]
    assert len(spare) == 2
    for q in border:
        if q <= ne:
            v[q].z = -0.50
    a, b, c = center, *spare
    v[a] = Vector((-33, -20.804, -0.044))
    v[b] = Vector((32.88, -20.804, -0.044))
    v[c] = Vector((32.88, -14.94, -0.044))
    low = len(v)
    v.extend(Vector((v[q].x, v[q].y, -0.50)) for q in (a, b, c))
    aa, bb, cc = range(low, low + 3)
    for idx, j in enumerate(border):
        k = border[(idx + 1) % len(border)]
        if j == ne or k == sw:
            start, end, r, s = (j, k, c, cc) if j == ne else (k, j, a, aa)
            for tri in [
                (start, top[start], r),
                (r, top[start], top[end]),
                (r, top[end], end),
                (r, s, start),
            ]:
                face(tri if k == sw else tri[::-1])
        elif k in spare:
            face((top[j], j, top[k]))
        elif j in spare:
            face((top[j], j - 1, k, top[k]))
        else:
            face((top[j], j, k, top[k]))
    face((a, b, bb, aa))
    face((b, c, cc, bb))
    cap([*range(sw, se + 1), bb, aa])
    cap([q for q in range(se, ne + 1) if q not in spare] + [cc, bb])
    cap([a, b, c, *range(ne + 1, len(old.vertices))])
    mesh = bpy.data.meshes.new("Return")
    mesh.from_pydata([p - ob.location for p in v], [], sides)
    mesh.materials.append(old.materials[0])
    layer = mesh.uv_layers.new(name="UVMap")
    for loop, pair in zip(layer.data, uv, strict=True):
        loop.uv = pair
    mesh.update()
    assert not mesh.validate()
    ob.data = mesh
    bpy.data.meshes.remove(old)
    mesh.name = ob.name


for i in range(4):
    extend(bpy.data.objects[f"RJSM_Terminal_Walk_LOD{i}"])
bpy.ops.wm.save_as_mainfile(
    filepath=str(dst / "RJSM_Terminal.blend"), relative_remap=False
)
