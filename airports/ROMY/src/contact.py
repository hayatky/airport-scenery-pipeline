"""Check road cars against the apron and access surfaces using reopened mesh geometry."""

import bpy, sys, json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
origin = V((-148, -405, 0))
road = []
fleet = []
cache = {}
for ob in scene.objects:
    section = ob.get("ROMY_section", "")
    if ob.type != "MESH":
        continue
    if section in {"70", "72", "73", "74"} and ob.data.name.startswith(("Rental ", "Cab")):
        fleet.append(ob)
    elif section in {
        "71",
        "72",
        "73",
        "74",
        "75",
        "76",
        "10",
        "13",
        "14",
        "50",
        "51",
        "52",
        "55",
        "60",
        "61",
        "62",
        "63",
        "80",
        "82",
        "44",
    }:
        b = [ob.matrix_world @ V(c) for c in ob.bound_box]
        if min(p.z for p in b) > 2 or max(p.z for p in b) < -0.04:
            continue
        if len(ob.data.polygons) > 900000:
            continue
        road.append(
            (
                ob,
                ob.matrix_world.inverted(),
                min(p.x for p in b),
                max(p.x for p in b),
                min(p.y for p in b),
                max(p.y for p in b),
            )
        )


def cast(p):
    r = []
    for ob, inv, x1, x2, y1, y2 in road:
        if not (x1 <= p.x <= x2 and y1 <= p.y <= y2):
            continue
        if ob not in cache:
            cache[ob] = BVHTree.FromObject(ob, deps)
        v = cache[ob].ray_cast(inv @ p, V((0, 0, -1)), 0.8)[0]
        if v != None:
            r.append(((ob.matrix_world @ v).z, ob.name))
    return max(r) if r else (-9, "no ground")


result = {
    "cars": len(fleet),
    "tyre_samples": len(fleet) * 4,
    "tyre_tolerance_m": 0.029,
    "tyre_errors": [],
    "body_intersections": [],
    "overlapping_vehicles": [],
}
contact = []
for i, o in enumerate(fleet):
    p = o.matrix_world
    for k in [-1, 1]:
        for v in [-1.332, 1.317]:
            foot = p @ V((k * 0.784, v, 0.003))
            z, name = cast(foot + V((0, 0, 0.29)))
            dz = round(foot.z - z, 4)
            contact.append(abs(dz))
            if abs(dz) > 0.029:
                result["tyre_errors"].append(
                    [o.name, [round(n, 3) for n in foot - origin], dz, name]
                )
    # Longitudinal chords across the body (not the mirrors).
    for dx in [-0.78, 0, 0.78]:
        a = p @ V((dx, -1.96, 0.56))
        b = p @ V((dx, 1.96, 0.56))
        for ob, inv, x1, x2, y1, y2 in road:
            if max(a.x, b.x) < x1 or min(a.x, b.x) > x2 or max(a.y, b.y) < y1 or min(a.y, b.y) > y2:
                continue
            if ob not in cache:
                cache[ob] = BVHTree.FromObject(ob, deps)
            v = cache[ob].ray_cast(inv @ a, inv.to_3x3() @ (b - a).normalized(), (b - a).length)[0]
            if v != None:
                result["body_intersections"].append(
                    [o.name, [round(n, 2) for n in ob.matrix_world @ v - origin], ob.name]
                )
    for prev in fleet[:i]:
        if (o.location - prev.location).length > 5:
            continue
        outlines = []
        for vehicle in (o, prev):
            outlines.append(
                [
                    vehicle.matrix_world @ V((k * 0.892, t * 2.115, 0.51))
                    for k in [-1, 1]
                    for t in [-1, 1]
                ]
            )
        hit = True
        for v in [o, prev]:
            for axis in [V((1, 0, 0)), V((0, 1, 0))]:
                axis = v.matrix_world.to_3x3() @ axis
                a, b = [[p.dot(axis) for p in pts] for pts in outlines]
                if max(a) < min(b) or max(b) < min(a):
                    hit = False
        if hit:
            result["overlapping_vehicles"].append([o.name, prev.name])
result["maximum_abs_difference_m"] = max(contact)
result["passed"] = all(
    not result[k] for k in ("tyre_errors", "body_intersections", "overlapping_vehicles")
)
with Path(sys.argv[-1]).open("x") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("CONTACT", {k: len(v) if isinstance(v, list) else v for k, v in result.items()})
if not result["passed"]:
    raise RuntimeError("Review contacts")
