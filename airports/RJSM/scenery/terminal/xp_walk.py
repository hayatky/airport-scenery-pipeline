"""XP only. Replace the sidewalk in a copy of the shifted terminal."""

import itertools
import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Vector

src = Path(bpy.data.filepath).parent
dest = Path(sys.argv[-1]).resolve()
dest.mkdir()
shutil.copytree(src / "textures", dest / "textures")
for filename in ("route.json", "lettering.json"):
    shutil.copyfile(src / filename, dest / filename)


def z(y):
    return 0.13 - (y + 20.864) * 0.0165 / 5.924


for level in range(4):
    ob = bpy.data.objects[f"RJSM_Terminal_Walk_LOD{level}"]
    old = ob.data
    mesh = bpy.data.meshes.new("WalkNew")
    # A single sloping manifold. Keep both turns in every LOD.
    xs = {sign * x for sign in (-1, 1) for x in (16.35, 16.5, 16.8, 16.95, 33)}
    ys = [-20.864, -18.3, -18.15, -17.85, -17.7, -15.08, -14.94]
    if level < 3:
        ys.insert(1, -20.78)
        xs.update(sign * x for sign in (-1, 1) for x in range(18, 33, (2, 4, 8)[level]))
    if level < 2:
        ys.insert(-2, -16.4)
        xs.update(round(-16.35 + i * 1.5, 3) for i in range(1, 22))
    elif level == 2:
        xs.update([-11, -5.5, 0, 5.5, 11])

    xs = sorted(xs)
    vs = [(x, y, z(y)) for y in ys for x in xs]
    faces = []
    uvs = []
    n = len(xs)

    for j, (a, b) in enumerate(itertools.pairwise(ys)):
        for i, (left, r) in enumerate(itertools.pairwise(xs)):
            k = i + j * n
            faces.append((k, k + 1, k + n + 1, k + n))
            x, y = abs((left + r) / 2), (a + b) / 2
            uv = []

            for u, v in [(0, 0), (1, 0), (1, 1), (0, 1)]:
                X = left + (r - left) * u
                Y = a + (b - a) * v
                if 16.35 < x < 16.95 and -18.3 < y < -17.7:
                    U, V = (
                        1548 + 100 * (X - (16.35 if X > 0 else -16.95)),
                        1423 + 100 * (Y + 18.3),
                    )
                elif 16.5 < x < 16.8 and -17.7 < y < -15.08:
                    U, V = 1805 + v * min(200, (b - a) * 40 / 0.3), 1448 + 40 * (1 - u)
                elif x < 16.35 and -18.15 < y < -17.85:
                    if level < 2:
                        U, V = 1805 + u * (r - left) * 40 / 0.3, 1448 + 40 * v
                    else:
                        U, V = 1805 + 221 * u, 1420 + 13 * v
                else:
                    U, V = (
                        (1032 + 112 * u, 392 + 112 * v)
                        if j == 0 and level < 3
                        else (1416 + 112 * u, 264 + 112 * v)
                    )
                uv.append((U / 2048, V / 2048))
            uvs += uv
    border = [
        *range(n),
        *range(2 * n - 1, len(vs) - n, n),
        *range(len(vs) - 1, len(vs) - n - 1, -1),
        *range(len(vs) - 2 * n, 0, -n),
    ]
    k = len(vs)
    vs.append((0, -17.9, -0.044))
    vs.extend([(*vs[q][:2], -0.044) for q in border])
    for i, p in enumerate(border):
        j = (i + 1) % len(border)
        faces.extend([(p, k + i + 1, k + j + 1, border[j]), (k, k + j + 1, k + i + 1)])
        uvs.extend(
            [
                (0.51, 0.2),
                (0.51, 0.24),
                (0.55, 0.24),
                (0.55, 0.2),
                (0.51, 0.2),
                (0.54, 0.24),
                (0.55, 0.2),
            ]
        )
    mesh.from_pydata([Vector(v) - ob.location for v in vs], [], faces)
    mesh.materials.append(old.materials[0])
    uv = mesh.uv_layers.new(name="UVMap")
    assert len(uv.data) == len(uvs)
    for loop, val in zip(uv.data, uvs, strict=True):
        loop.uv = val
    ob.data = mesh
    assert not mesh.validate()
    assert min(min(a, b) for a, b in uvs) > 0 and max(max(a, b) for a, b in uvs) < 1

    bpy.data.meshes.remove(old)
    mesh.name = ob.name
bpy.ops.wm.save_as_mainfile(
    filepath=str(dest / "RJSM_Terminal.blend"), relative_remap=False
)
