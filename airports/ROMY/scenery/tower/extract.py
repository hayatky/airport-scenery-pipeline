# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure the evaluated ROMY reference without changing the scene."""

import json
from pathlib import Path

import bpy

MIXED = "Operations gallery / seams"
INCLUDE = {
    "Tower shaft",
    "Tower gallery",
    "Cab interior • schematic",
    "Roof instruments",
    "Cab ceiling and furnishing",
    "Task chairs and displays",
    MIXED,
}
DESIGN = {
    "source": "src/service.py + src/ancillary.py (reference design, not surveyed)",
    "center_service_m": [128, 8.5],
    "center_world_m": [-20, -396.5, 0],
    "shaft_xyz_m": [9, 9.8, 20.7],
    "band_base_z_m": [4.26, 8.37, 12.65, 16.92, 20.22],
    "band_thickness_m": 0.22,
    "cab": {
        "segments": 12,
        "first_vertex_deg": 15,
        "bottom_z_radius_m": [22.98, 5.51],
        "top_z_radius_m": [26.16, 6.22],
        "deck_z_radius_m": [21.63, 6.96],
        "console_count": 10,
        "floor_top_z_m": 22.95,
    },
    "roof_top_z_m": 27.54,
    "central_mast_top_z_m": 31.55,
}


def measure():
    graph = bpy.context.evaluated_depsgraph_get()
    groups = {"included": [], "excluded": []}
    points = []
    materials = set()
    sections = sorted(
        (c for c in bpy.data.collections if c.name[:2] in {"50", "54"}),
        key=lambda c: c.name,
    )
    for section in sections:
        for obj in sorted(section.all_objects, key=lambda o: o.name):
            entry = dict(section=section.name[:2], name=obj.name, type=obj.type)
            if obj.type != "MESH":
                groups["excluded"].append(entry)
                continue
            evaluated = obj.evaluated_get(graph)
            mesh = evaluated.data
            mesh.calc_loop_triangles()
            coords = [evaluated.matrix_world @ v.co for v in mesh.vertices]
            # Both clusters are isolated. Never split a crossing triangle.
            selected = [
                obj.name in INCLUDE and (obj.name != MIXED or p.x > -37) for p in coords
            ]
            counts = [0, 0]
            for tri in mesh.loop_triangles:
                flags = {selected[i] for i in tri.vertices}
                if len(flags) != 1:
                    raise ValueError("Boundary crosses a triangle")
                inside = flags.pop()
                counts[inside] += 1
                if inside:
                    materials.add(
                        evaluated.material_slots[tri.material_index].material.name
                    )
            points.extend(p for p, keep in zip(coords, selected, strict=True) if keep)
            for keep, key in enumerate(("excluded", "included")):
                if counts[keep]:
                    groups[key].append(
                        dict(
                            entry,
                            vertices=selected.count(bool(keep)),
                            triangles=counts[keep],
                        )
                    )
    if {r["name"] for r in groups["included"]} != INCLUDE:
        raise ValueError("Unexpected tower inventory")
    return {
        "reference": "v0.1.0",
        "design": DESIGN,
        "split_world_x_m": {MIXED: {"include_above": -37}},
        **groups,
        "baseline": {
            "vertices": len(points),
            "triangles": sum(r["triangles"] for r in groups["included"]),
            "materials": sorted(materials),
            "bounds_world_m": [
                [round(fn(p[i] for p in points), 5) for i in range(3)]
                for fn in (min, max)
            ],
        },
        "all_triangles": sum(
            r.get("triangles", 0) for rows in groups.values() for r in rows
        ),
    }


if __name__ == "__main__":
    Path(__file__).with_name("spec.json").write_text(
        json.dumps(measure(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
