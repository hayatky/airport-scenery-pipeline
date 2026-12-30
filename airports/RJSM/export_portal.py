# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender checks on the exported XP u-shift opening, not the authoring mesh."""

import json
import sys
from pathlib import Path

from mathutils.bvhtree import BVHTree

w = Path(sys.argv[-1])
qa = json.loads((w.parent / "qa.json").read_text())["lods"]
data = []
for p in w.rglob("*.obj"):
    rows = p.read_text().splitlines()
    v = [
        (float(s[1]), -float(s[3]), float(s[2]))
        for s in map(str.split, rows)
        if s and s[0] == "VT"
    ]
    ix = [int(k) for s in rows if s.startswith("IDX") for k in s.split()[1:]]
    spans = [tuple(map(int, s.split()[1:])) for s in rows if s.startswith("TRIS ")]
    data.append((v, ix, spans))
assert len(data) == 2
for lod in range(4):
    pts = []
    tri = []
    for v, ix, spans in data:
        if lod >= len(spans):
            continue
        a, n = spans[lod]
        for i in range(a, a + n, 3):
            j = len(pts)
            pts.extend(v[k] for k in ix[i : i + 3])
            tri.append((j, j + 1, j + 2))
    tree = BVHTree.FromPolygons(pts, tri, all_triangles=True)

    def ray(x, y, z, vec=(0, -1, 0), distance=5.3, tree=tree):
        p = tree.ray_cast((x, y, z), vec, distance)[0]
        return tuple(round(n, 5) for n in p) if p is not None else None

    maxy = max(q[1] for q in pts)
    assert not any(
        19.9 < x < 24.1 and y > 15.4 and (z > 4.1 or z < 3.5) for x, y, z in pts
    )
    assert not any(16.5 < x < 19.1 and y > 15.5 and z > 4.2 for x, y, z in pts)
    assert (
        maxy < 22
        and len(tri) == qa[f"{lod + 1}0_LOD{lod}"]["metrics"]["evaluated_triangles"]
    )
    print(
        "LOD",
        lod,
        "tris",
        len(tri),
        "max y",
        maxy,
        "closure",
        ray(22, 15.85, 5.7),
        "new",
        ray(17.833, 15.85, 5.7),
    )
    if "--closed-join" in sys.argv and lod < 3:
        for z in (4.54, 5.35, 6.4, 6.85):
            assert ray(22, 15.85, z)
            for x in (16.633, 17.233, 17.833, 18.433, 19.033):
                hit = ray(x, 15.85, z)
                assert hit and 12 <= hit[1] <= 15.15, hit
                if 16.91 < x < 18.70 and z < 6.66:
                    assert hit[1] <= 12.5001, hit
                else:
                    assert hit[1] >= 14.95, hit
        for t in tri:
            assert not all(
                min(axis) < hi and max(axis) > lo
                for axis, lo, hi in zip(
                    zip(*(pts[j] for j in t), strict=True),
                    (16.9101, 12.5001, 4.5001),
                    (18.6999, 15.2499, 6.6599),
                    strict=True,
                )
            ), t
        print("Closed doorway and clear bridge volume")
        continue
    for z in (4.54, 5.35, 6.4, 6.85):
        assert ray(22, 15.85, z)
        for x in (16.633, 17.233, 17.833, 18.433, 19.033):
            assert bool(ray(x, 15.85, z)) == (lod == 3)
    if lod < 3:
        left, right, top = [
            ray(17.833, 15, 5.7, d) for d in ((-1, 0, 0), (1, 0, 0), (0, 0, 1))
        ]
        print("jambs, lintel", left, right, top)
        assert (
            abs(left[0] - 16.581) < 0.0001
            and abs(right[0] - 19.085) < 0.0001
            and abs(top[2] - 6.9035) < 0.0001
        )
        for x in (16.59, 17.833, 19.075):
            for y in (12.92, 14, 14.99):
                assert ray(x, y, 4.7, (0, 0, -1))[2] == 4.5
        for t in tri:
            a, b, c = (pts[j] for j in t)
            assert not all(
                min(r) < hi and max(r) > lo
                for r, lo, hi in zip(
                    zip(a, b, c, strict=True),
                    (16.582, 12.92, 4.501),
                    (19.084, 15.24, 6.901),
                    strict=True,
                )
            ), (a, b, c)
        print(
            "desk",
            ray(21.82, 12.35, 5.8, (0, 0, -1)),
            ray(18.69, 12.35, 5.8, (0, 0, -1)),
        )
        if lod < 3:
            assert ray(21.82, 12.35, 5.8, (0, 0, -1))[2] == 5.53
        assert ray(18.69, 12.35, 5.8, (0, 0, -1))[2] == 4.5
