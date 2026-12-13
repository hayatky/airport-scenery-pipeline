# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolate the offices and their four signs, excluding tower and yard."""

import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from airports.ROMY.scenery.jetway.extract import (  # noqa: E402
    bounds,
    center,
    objects,
    placement,
    save,
)

slab = bpy.data.objects["Annex floor and entrance 130"]
origin = center(slab, 0, 8)
extent = bounds([slab.matrix_world @ v.co for v in slab.data.vertices[:8]])
rows = objects(
    "50",
    (
        "Annex floor and entrance 130",
        "External trim / 130",
        "Office furnishing 130 /",
        "受 付",
        "自動ドア",
        "関係者入口",
    ),
)
assert len(rows) == 8
save(
    HERE,
    dict(
        center_world_m=origin,
        slab_world_m=extent,
        width_m=extent[1][0] - extent[0][0],
        depth_m=extent[1][1] - extent[0][1],
        height_m=8.12,
        **placement(origin),
    ),
    rows,
)
