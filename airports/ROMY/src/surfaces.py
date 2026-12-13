"""Sample finished surfaces directly from evaluated Blender objects, in world metres."""

import bpy, sys, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from itertools import chain

scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
wanted = {"10", "13", "20", "22", "23", "24", "27", "33", "35", "36", "40", "41", "42", "43", "44"}
wanted.update(
    ["60", "61", "62", "63", "70", "71", "72", "73", "74", "75", "76", "14", "26", "30", "31"]
)
trees = []
for o in scene.objects:
    if (
        o.type != "MESH"
        or o.get("ROMY_section") not in wanted
        or o.name.startswith(
            ("Grass ears", "Rubber deposits", "Pavement patches", "Apron markings")
        )
    ):
        continue
    b = [o.matrix_world @ Vector(p) for p in o.bound_box]
    r = [(min(p[i] for p in b), max(p[i] for p in b)) for i in range(3)]
    trees.append((o, r, o.matrix_world.inverted()))
cache = {}


def surface(x, y, z):
    ret = []
    for o, r, inv in trees:
        if not (
            r[0][0] - 0.001 <= x <= r[0][1] + 0.001
            and r[1][0] - 0.001 <= y <= r[1][1] + 0.001
            and r[2][0] < z
            and r[2][1] > z - 2
        ):
            continue
        if o not in cache:
            cache[o] = BVHTree.FromObject(o, deps)
        loc, *_ = cache[o].ray_cast(inv @ Vector((x, y, z)), inv.to_3x3() @ Vector((0, 0, -1)), 2.0)
        if loc is not None:
            ret.append(((o.matrix_world @ loc).z, o.name))
    return max(ret) if ret else (None, None)


summary = {}


def sample(name, path, tol):
    samples = []
    for pa, pb in zip(path, path[1:]):
        a, b = Vector(pa), Vector(pb)
        steps = max(1, round((a - b).length / 0.28))
        for i in range(steps + 1):
            x, y, z = a.lerp(b, i / steps)
            val, who = surface(x, y, z + 0.55)
            samples.append(
                (
                    round(abs(val - z), 4) if val != None else 99,
                    [round(v, 3) for v in (x, y, z)],
                    who,
                )
            )
    bad = [pt for pt in samples if pt[0] > tol]
    summary[name] = {
        "samples": len(samples),
        "tolerance_m": tol,
        "max_deviation_m": max(p[0] for p in samples),
        "outside_tolerance": len(bad),
        "examples": bad[:4],
    }


def local(points):
    return [(x - 148, y - 405, z) for x, y, z in points]


sample(
    "Runway centre",
    [
        (-1000, 0, -4.9),
        (-785, 0, -6.4),
        (-540, 0, -4.4),
        (-480, 0, -4),
        (-220, 0, -1.9),
        (260, 0, 2.2),
        (520, 0, 2.8),
        (740, 0, 2.8),
        (1000, 0, 2.9),
    ],
    0.08,
)
for x, name, h in [(0, "T1", 40.9 + (45 - 40.9) * 220 / 480 - 42.8), (-220, "T2", -1.9)]:
    sample(name, [(x, -3, h), (x, -22.5, h), (x, -252.5, 0), (x, -265, 0), (x, -365, 0)], 0.08)
exec(Path(__file__).with_name("paths.py").read_text())
for name, pts in journeys.items():
    tol = 0.09
    if "stairs" in name or "Stairs" in name or "escalator" in name or name == "Entrance to 2F":
        tol = 0.235
    elif name.startswith("PBB"):
        tol = 0.24
    elif name.startswith("Parking") or name.startswith("Drop off") or name == "Arcade":
        tol = 0.15
    sample(name, local(pts), tol)
out = Path(sys.argv[-1])
with out.open("x") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)
for name, result in summary.items():
    print(name, result)
assert all(r["outside_tolerance"] == 0 for r in summary.values()), "Inspect height differences"
