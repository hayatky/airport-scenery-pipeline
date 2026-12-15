"""Test actual LOD0 pier meshes in the terminal frame, in metres."""

import json
import sys
from math import cos, radians, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.RJNW.scenery._common import coords


def tree(objects, offset=None):
    if offset is None:
        offset = Vector()
    vertices, faces = [], []
    for obj in objects:
        start = len(vertices)
        vertices.extend(obj.matrix_world @ v.co - offset for v in obj.data.vertices)
        faces.extend(tuple(start + i for i in p.vertices) for p in obj.data.polygons)
    assert faces
    return BVHTree.FromPolygons(vertices, faces)


work, terminal = map(Path, sys.argv[-2:])
config = json.loads(
    Path(__file__).with_name("manifest.json").read_text(encoding="utf-8")
)
bpy.ops.wm.open_mainfile(filepath=str(terminal.resolve()))
piers = {}
for gate, (x, y) in coords.pier_ends().items():
    objects = [
        o for o in bpy.data.collections["10_LOD0"].objects if f"_Pier{gate}" in o.name
    ]
    print(gate, [o.name for o in objects])
    piers[gate] = tree(objects, Vector((x, y, 0)))
bpy.ops.wm.open_mainfile(filepath=str((work / "RJNW_Jetway.blend").resolve()))
report = {}
for lod in range(4):
    objects = bpy.data.collections[f"{lod + 1}0_LOD{lod}"].objects
    walls = tree(
        [
            o
            for o in objects
            if "_Vestibule_" in o.name or "_Rotunda_" in o.name or "_Curtain_" in o.name
        ]
    )
    # Probe between jambs, away from the shared edge at each sector boundary.
    for lo, hi, enclosed in ((-110, -23, True), (-23, 23, False), (23, 155, True)):
        for degree in range(lo, hi):
            a = radians(degree + 0.5)
            direction = Vector((sin(a), cos(a), 0))
            for z in (4.1, 4.9, 5.6, 6.1):
                hit = walls.ray_cast(Vector((0, 0, z)), direction, 3)[0]
                assert (hit is not None) == enclosed, (lod, degree, z, hit)

for gate in config["placement"]["instances"]:
    number = gate["gate"]
    result = report[number] = dict(rays=0, blocked=0, inner_frame_intersections=0)
    for lod in range(4):
        objects = bpy.data.collections[f"{lod + 1}0_LOD{lod}"].objects
        fixed = tree([o for o in objects if "_Vestibule_" in o.name])
        moving = tree(
            [
                o
                for o in objects
                if "_Vestibule_" not in o.name and "_Curtain_" not in o.name
            ]
        )
        rotor = tree([o for o in objects if "_Rotunda_" in o.name])
        curtain = next(o.data for o in objects if "_Curtain_" in o.name)
        panels = [tuple(p.vertices) for p in curtain.polygons]
        frame = next(o.data for o in objects if "_InnerFrame_" in o.name)
        faces = [tuple(p.vertices) for p in frame.polygons]
        for yaw in range(-60, 61):
            rest = Matrix.Rotation(radians(gate["heading"] - coords.HEADING), 3, "Z")
            spin = Matrix.Rotation(radians(yaw), 3, "Z") @ rest
            inv = spin.transposed()
            # The XP panel turns rigidly. MSFS blends the two bone transforms.
            half = Matrix.Rotation(radians(-yaw / 2), 3, "Z")
            skin = (Matrix.Identity(3) + Matrix.Rotation(radians(-yaw), 3, "Z")) * 0.5
            xp, ms = [
                BVHTree.FromPolygons([mat @ v.co for v in curtain.vertices], panels)
                for mat in (half, skin)
            ]
            # All wall profiles are vertical. Sample the complete tunnel sector at mid-height.
            origin = Vector((0, 0, 5))
            for degree in range(-23, 23):
                a = radians(degree + 0.5)
                ray = Vector((sin(a), cos(a), 0))
                turned = Matrix.Rotation(radians(-yaw), 3, "Z") @ ray
                for mesh, direction in (
                    (rotor, ray),
                    (fixed, turned),
                    (xp, turned),
                    (ms, turned),
                ):
                    assert mesh.ray_cast(origin, direction, 3)[0] is None, (
                        lod,
                        yaw,
                        degree,
                    )
            frame_tree = BVHTree.FromPolygons(
                [inv @ v.co for v in frame.vertices], faces
            )
            hits = piers[number].overlap(frame_tree)
            result["inner_frame_intersections"] += len(hits)
            for x in (-0.6, 0, 0.6):
                for z in (4.1, 4.9, 5.6, 6.1):
                    origin = Vector((x, 3.5, z))
                    direction = Vector((0, -1, 0))
                    result["rays"] += 1
                    for mesh, mat in (
                        (fixed, rest),
                        (moving, spin),
                        (xp, rest),
                        (ms, rest),
                    ):
                        if (
                            mesh.ray_cast(mat @ origin, mat @ direction, 3.5)[0]
                            is not None
                        ):
                            result["blocked"] += 1
                            break
    print(number, result)
(work / "clearance.json").write_text(json.dumps(report, indent=2) + "\n")
assert not any(r["blocked"] or r["inner_frame_intersections"] for r in report.values())
