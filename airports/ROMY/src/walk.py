"""Line-of-sight checks at multiple heights along chosen routes. No accessibility claim."""

import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

deps = bpy.context.evaluated_depsgraph_get()
trees = {}
offset = Vector((-148, -405, 0))
exec(Path(__file__).with_name("paths.py").read_text())
paths = journeys
results = {name: [] for name in paths}
for ob in bpy.context.scene.objects:
    if ob.type != "MESH" or ob.get("ROMY_section") not in [
        str(i) for i in [*range(10, 40), *range(60, 77)]
    ]:
        continue
    inv = ob.matrix_world.inverted()
    box = [ob.matrix_world @ Vector(p) - offset for p in ob.bound_box]
    low = [min(p[k] for p in box) for k in range(3)]
    high = [max(p[k] for p in box) for k in range(3)]
    for title, route in paths.items():
        for a, b in zip(route, route[1:]):
            if any(
                min(a[i], b[i]) > high[i] + 0.28
                or max(a[i], b[i]) + (2 if i == 2 else 0.28) < low[i]
                for i in range(3)
            ):
                continue
            if ob not in trees:
                trees[ob] = BVHTree.FromObject(ob, deps)
            direction = Vector(b) - Vector(a)
            right = Vector((direction.y, -direction.x, 0)).normalized()
            for h in (
                [0.41, 1.15, 1.77]
                if any(t in title.lower() for t in ["stairs", "escalator", "entrance to 2f"])
                else [0.155, 0.41, 1.15, 1.77]
            ):
                for side in [0, -0.28, 0.28]:
                    shift = offset + Vector((0, 0, h)) + side * right
                    p = inv @ (Vector(a) + shift)
                    q = inv @ (Vector(b) + shift)
                    v = trees[ob].ray_cast(p, (q - p).normalized(), (q - p).length)[0]
                    if v is not None:
                        results[title].append(
                            [ob.name, side, [round(u, 3) for u in (ob.matrix_world @ v - offset)]]
                        )
with Path(sys.argv[-1]).open("x") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("INTERSECTIONS", results)
