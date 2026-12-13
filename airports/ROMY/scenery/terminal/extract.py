# SPDX-License-Identifier: GPL-3.0-or-later
"""Read the reference scene and derive the placement from the tower datum."""

import json
from math import cos, degrees, radians, sin, sqrt
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
INTERIOR = {
    "Porcelain and tactile guides",
    "Acoustic ceiling & integrated light",
    "Central stairs",
    "Airline desks",
    "Clerestory / suspended panels",
    "Atrium flight board",
}


def placement(center):
    tower = json.loads((HERE.parent / "tower/manifest.json").read_text())["placement"]
    origin = json.loads((HERE.parent / "tower/spec.json").read_text())["design"][
        "center_world_m"
    ]
    dx, dy, _ = Vector(center) - Vector(origin)
    h = radians(tower["heading"])
    east = dx * cos(h) + dy * sin(h)
    north = -dx * sin(h) + dy * cos(h)
    # WGS84 local tangent plane, meridional and prime vertical radii.
    phi = radians(tower["lat"])
    f = 1 / 298.257223563
    e2 = f * (2 - f)
    q = 1 - e2 * sin(phi) ** 2
    n = 6378137 / sqrt(q)
    m = n * (1 - e2) / q
    return dict(
        delta_xy_m=[dx, dy],
        east_north_m=[east, north],
        placement=dict(
            approximate=True,
            lat=round(tower["lat"] + degrees(north / m), 8),
            lon=round(tower["lon"] + degrees(east / (n * cos(phi))), 8),
            heading=tower["heading"],
        ),
    )


def bounds(points):
    return [[round(fn(p[i] for p in points), 5) for i in range(3)] for fn in (min, max)]


def measure():
    graph = bpy.context.evaluated_depsgraph_get()
    body = []
    inside = []
    anchor = bpy.data.objects["Foundation / porches"]
    # First slab in src/terminal.py, before the forecourt paving.
    slab = bounds([anchor.matrix_world @ v.co for v in anchor.data.vertices[:8]])
    center = [(slab[0][i] + slab[1][i]) / 2 for i in range(2)] + [0]
    if center != [-148, -413, 0]:
        raise ValueError(slab)
    for c in sorted(bpy.data.collections, key=lambda c: c.name):
        for o in sorted(c.objects, key=lambda o: o.name):
            main = c.name[:2] in {"10", "11", "12", "13", "14"}
            if not main and o.name not in INTERIOR:
                continue
            if o.type != "MESH":
                continue
            obj = o.evaluated_get(graph)
            mesh = obj.data
            mesh.calc_loop_triangles()
            (body if main else inside).append(
                dict(
                    section=c.name[:2],
                    name=o.name,
                    vertices=len(mesh.vertices),
                    triangles=len(mesh.loop_triangles),
                    bounds_world_m=bounds(
                        [obj.matrix_world @ v.co for v in mesh.vertices]
                    ),
                )
            )

    def summary(rows):
        return dict(
            objects=len(rows),
            triangles=sum(r["triangles"] for r in rows),
            bounds_world_m=bounds([p for r in rows for p in r["bounds_world_m"]]),
        )

    return dict(
        reference="v0.1.0",
        design=dict(
            center_world_m=center,
            group_world_m=list(anchor.location),
            slab_world_m=slab,
            portal_x_m=[-44, 11.5, 53],
            entrance_x_m=[-40.25, 0, 40.25],
            **placement(center),
        ),
        baseline=summary(body),
        included=body,
        interior_reference=summary(inside),
        interior_objects=inside,
    )


if __name__ == "__main__":
    spec = measure()
    (HERE / "spec.json").write_text(
        json.dumps(spec, ensure_ascii=False, indent=2) + "\n"
    )
