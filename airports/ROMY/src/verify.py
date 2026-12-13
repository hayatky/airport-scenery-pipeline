"""Read-only QA on a reopened scene. Example: zsh blender.sh verify model/ROMY.blend work/check.json"""

import sys, bpy, math, json
from pathlib import Path
from mathutils import Vector
import numpy as np

args = sys.argv[sys.argv.index("--") + 1 :]
dest = Path(args[0])
if dest.exists():
    raise FileExistsError(dest)
S = bpy.context.scene
D = bpy.data
bpy.context.view_layer.update()


def bounds(objects):
    p = [o.matrix_world @ Vector(v) for o in objects if o.type == "MESH" for v in o.bound_box]
    return [[round(fn(v[k] for v in p), 4) for k in range(3)] for fn in [min, max]] if p else None


names = {c.name[:2]: c for c in S.collection.children}
report = {
    "file": Path(bpy.data.filepath).name,
    "blender": bpy.app.version_string,
    "objects": len(S.objects),
    "meshes": len(D.meshes),
    "faces_unique": sum(len(m.polygons) for m in D.meshes),
    "faces_instanced": sum(len(o.data.polygons) for o in S.objects if o.type == "MESH"),
    "materials": len(D.materials),
    "cameras": len([o for o in S.objects if o.type == "CAMERA"]),
    "origin": S["Origin"],
    "axis": S["Axis X"],
    "collections": {
        c.name: {"objects": len(c.objects), "bounds": bounds(c.objects)}
        for c in S.collection.children
    },
    "external": [str(p) for p in bpy.utils.blend_paths(absolute=True) if p],
    "errors": [],
}
issues = report["errors"]


def check(test, msg):
    if not test:
        issues.append(msg)


check(not report["external"], "unexpected external file")
check(not D.libraries, "external library")
check(S.unit_settings.system == "METRIC" and S.unit_settings.scale_length == 1, "units")
for ob in S.objects:
    if ob.type == "MESH":
        check(all(math.isfinite(v) for row in ob.matrix_world for v in row), ob.name + " transform")
        check(
            all(m.material for m in ob.material_slots) and len(ob.material_slots) > 0,
            ob.name + " material",
        )
for me in D.meshes:
    check(len(me.polygons) > 0, me.name + " empty")
    arr = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", arr)
    check(np.isfinite(arr).all(), me.name + " invalid coordinates")
if len(args) == 1:
    expected = "10 11 12 13 14 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 50 51 52 53 54 55 60 61 62 63 70 71 72 73 74 75 76 80 81 82 83 90".split()
    check(len(names) == len(S.collection.children), "duplicate section number")
    for ob in S.objects:
        if ob.type == "MESH":
            check(ob["ROMY_section"] == ob.users_collection[0].name[:2], ob.name + " section")
    for k in expected:
        check(k in names and len(names[k].objects) > 0, k + " collection missing")
    check(report["cameras"] == 177, "camera count")
    check(
        {int(o.name.split("_")[0]) for o in S.objects if o.type == "CAMERA"} == set(range(1, 178)),
        "camera identifiers",
    )
    report["parking_stalls"] = names["72"].get("Stalls")
    check(report["parking_stalls"] == 400, "parking layout")
    for k in ["14", "30", "31", "63", "75", "76", "83"]:
        check(
            any(o.type == "MESH" and len(o.data.polygons) > 20 for o in names[k].objects),
            k + " detail geometry missing",
        )
    rw = D.objects["RWY • 2000 x 45"]
    check(abs(rw.dimensions.x - 2000) < 0.01 and abs(rw.dimensions.y - 45) < 0.01, "runway")
    rp = sorted(set((round(v.co.x, 2), round(v.co.z + 42.8, 2)) for v in rw.data.vertices))
    report["runway_profile_m"] = rp
    check(
        rp
        == [
            (-1000, 37.9),
            (-785, 36.4),
            (-540, 38.4),
            (-480, 38.8),
            (-220, 40.9),
            (260, 45),
            (520, 45.6),
            (740, 45.6),
            (1000, 45.7),
        ],
        "profile mismatch",
    )
    ap = D.objects["Jointed slabs"]
    check(abs(ap.dimensions.x - 250) < 0.001 and abs(ap.dimensions.y - 110) < 0.001, "apron")
    report["apron_bounds"] = bounds([ap])
    for k, x in [("T1", 0), ("T2", -220)]:
        o = D.objects[k + " • 230 x 30"]
        xy = {(round(v.co.x, 2), round(v.co.y, 2)) for v in o.data.vertices}
        check(
            all((x + u, v) in xy for u in [-15, 15] for v in [-252.5, -22.5]),
            k + " taxiway corners",
        )
        report[k + "_including_fillets"] = bounds([o])
    bridges = [c for c in S.collection.children if "Passenger bridge" in c.name]
    check(len(bridges) == 3, "bridge count")
    for c in bridges:
        check(
            all(
                any(o.name.startswith(k) for o in c.objects)
                for k in ["Fixed truss", "Rotunda", "Telescoping", "Cab and accordion", "Wheels"]
            ),
            c.name + " components",
        )
        truss = next(o for o in c.objects if o.name.startswith("Fixed truss") and o.type == "MESH")
        check(bounds([truss])[0][1] <= -385.96, c.name + " gallery join")
    height = bounds(names["11"].objects)[1][2]
    report["roof_top"] = height
    check(abs(height - 23.4) < 0.05, "roof height")
    check(
        len([o for o in names["22"].objects if o.name.startswith("T-shaped belt")]) == 2,
        "conveyors",
    )
    check(
        len([o for o in names["72"].objects if o.name.startswith("Rental")]) > 150,
        "parking instances",
    )
    report["visible_parking_cars"] = len(
        [o for o in names["72"].objects if o.name.startswith("Rental")]
    )
    check(len([o for o in names["28"].objects if o.name.startswith("Guardians")]) == 1, "shisa")
else:
    for k in args[1:]:
        check(k in names and len(names[k].objects) > 0, k + " missing")
report["passed"] = not issues
dest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print("REOPEN", {k: v for k, v in report.items() if k != "collections"})
if issues:
    raise RuntimeError(issues)
