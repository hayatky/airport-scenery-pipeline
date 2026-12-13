# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure the fixed decks and cab bearings in the original scene."""

import json
import sys
from math import atan2, degrees, dist
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[3]))
from airports.ROMY.scenery.terminal.extract import bounds, placement  # noqa: E402


def objects(section, prefixes=()):
    graph = bpy.context.evaluated_depsgraph_get()
    rows = []
    for col in bpy.data.collections:
        if not col.name.startswith(section):
            continue
        for o in sorted(col.objects, key=lambda o: o.name):
            if o.type != "MESH" or (prefixes and not o.name.startswith(prefixes)):
                continue
            obj = o.evaluated_get(graph)
            mesh = obj.data
            mesh.calc_loop_triangles()
            rows.append(
                dict(
                    section=section,
                    name=o.name,
                    triangles=len(mesh.loop_triangles),
                    bounds_world_m=bounds(
                        [obj.matrix_world @ v.co for v in mesh.vertices]
                    ),
                )
            )
    return rows


def center(obj, start, n):
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices[start : start + n]]
    return [round(sum(p[i] for p in pts) / n, 4) for i in range(2)] + [0]


def save(folder, design, rows):
    data = dict(
        reference="v0.1.0",
        design=design,
        baseline=dict(
            triangles=sum(o["triangles"] for o in rows),
            bounds_world_m=bounds([p for o in rows for p in o["bounds_world_m"]]),
        ),
        included=rows,
    )
    (folder / "spec.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    )


def measure():
    rows = []
    gates = []
    for gate in (3, 5, 6):
        group = objects(f"3{gate}")
        rows.extend(group)

        def part(prefix, group=group):
            return bpy.data.objects[
                next(o["name"] for o in group if o["name"].startswith(prefix))
            ]

        deck = part("Fixed truss")
        start = center(deck, 0, 4)
        hub = center(deck, 4, 4)
        cab = part("Cab and accordion")
        # First 32-sided bearing at Z=3.23. Gate 3 has two transition beams first.
        ring = [v for v in cab.data.vertices if abs(v.co.z - 3.23) < 1e-4][:32]
        assert len(ring) == 32
        end = center(cab, ring[0].index, 32)
        a = Vector(hub) - Vector(start)
        b = Vector(end) - Vector(hub)
        datum = placement(start)
        angle = degrees(atan2(a.x, a.y))
        datum["placement"]["heading"] = round(
            (datum["placement"]["heading"] + angle) % 360, 6
        )
        gates.append(
            dict(
                gate=gate,
                portal_world_m=start,
                hub_world_m=hub,
                cab_world_m=end,
                fixed_length_m=round(a.length, 4),
                fixed_angle_deg=round(angle, 6),
                tunnel_length_m=round(b.length, 4),
                tunnel_angle_deg=round(degrees(atan2(b.x, b.y)), 6),
                cab_error_m=round(dist(Vector(start) + a.normalized() * 36, end), 3),
                triangles=sum(o["triangles"] for o in group),
                **datum,
            )
        )
    save(
        HERE,
        dict(
            center_world_m=gates[1]["portal_world_m"],
            gates=gates,
            fixed_m=18,
            cab_y_m=36,
        ),
        rows,
    )


if __name__ == "__main__":
    measure()
