# SPDX-License-Identifier: GPL-3.0-or-later
"""Check convex faces for coplanar overlap and verify each solid touches another."""

import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import bpy

import bmesh  # isort: skip
from mathutils.bvhtree import BVHTree

for variant in ("Arc", "Bay", "Hall"):
    asset = "RJSM_B07North" + variant
    src = Path(sys.argv[-1]).resolve() / asset / (asset + ".blend")
    bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
    print(src.stem)
    for i in range(4):
        groups = defaultdict(list)
        for obj in bpy.data.collections[f"{i + 1}0_LOD{i}"].objects:
            vs = [obj.matrix_basis @ v.co for v in obj.data.vertices]
            for f in obj.data.polygons:
                p = [vs[a] for a in f.vertices]
                n = f.normal
                groups[tuple(round(x, 4) for x in (*n, n.dot(p[0])))].append(
                    (obj.name.split("_")[-2], p, n)
                )
        bad = set()
        for v in groups.values():
            for (name, p, n), (other, q, _) in combinations(v, 2):

                def gap(ax, p=p, q=q):
                    left = [ax.dot(r) for r in p]
                    right = [ax.dot(r) for r in q]
                    return (
                        min(max(left), max(right)) - max(min(left), min(right)) < 0.0001
                    )

                if not any(
                    gap((poly[j] - poly[j - 1]).cross(n).normalized())
                    for poly in (p, q)
                    for j in range(len(poly))
                ):
                    bad.add((name, other))
        assert not bad, (src.stem, i, bad)

    for i in range(4):
        mesh = bmesh.new()
        for o in bpy.data.collections[f"{i + 1}0_LOD{i}"].objects:
            verts = [mesh.verts.new(o.matrix_basis @ v.co) for v in o.data.vertices]
            for v in verts:
                v.tag = False
            for f in o.data.polygons:
                mesh.faces.new([verts[a] for a in f.vertices])
        mesh.normal_update()
        bodies = []
        for v in mesh.verts:
            if v.tag:
                continue
            todo = [v]
            island = set()
            while todo:
                q = todo.pop()
                if q.tag:
                    continue
                q.tag = True
                island.add(q)
                todo.extend(e.other_vert(q) for e in q.link_edges)
            vtx = list(island)
            fs = {f for v in island for f in v.link_faces}
            bodies.append(
                (
                    BVHTree.FromPolygons(
                        [v.co for v in vtx],
                        [[vtx.index(v) for v in f.verts] for f in fs],
                    ),
                    vtx,
                )
            )
        connected = {0}
        while True:
            new = connected | {
                j
                for j, (b, _) in enumerate(bodies)
                if j not in connected
                and any(b.overlap(bodies[k][0]) for k in connected)
            }
            if new == connected:
                break
            connected = new
        for j, (_, vs) in enumerate(bodies):
            assert j in connected, ("Detached", i, vs[0].co)
        mesh.free()
        print("Connected, no overlapping co-directed faces", src.stem, i)
