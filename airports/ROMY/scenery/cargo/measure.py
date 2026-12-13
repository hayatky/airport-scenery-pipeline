# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure a structural slab, retaining the entire collection as the baseline."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.ROMY.scenery.jetway.extract import (
    bounds,
    center,
    objects,
    placement,
    save,
)


def measure(here, sections, anchor, offset, footprint):
    slab = bpy.data.objects[anchor]
    origin = center(slab, 0, 8)
    extent = bounds([slab.matrix_world @ v.co for v in slab.data.vertices[:8]])
    for i, d in enumerate(offset):
        origin[i] = round(origin[i] + d, 4)
    rows = [row for section in sections for row in objects(section)]
    for row in rows:
        mesh = bpy.data.objects[row["name"]].data
        mesh.calc_loop_triangles()
        row["evaluated_triangles"] = row["triangles"]
        row["triangles"] = len(mesh.loop_triangles)
    save(
        here,
        dict(
            anchor=anchor,
            slab_world_m=extent,
            offset_m=offset,
            center_world_m=origin,
            main_footprint_m=footprint,
            **placement(origin),
        ),
        rows,
    )
