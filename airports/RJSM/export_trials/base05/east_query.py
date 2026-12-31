# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only test. Never serialize the source records."""

import json
import math
import sys
from pathlib import Path

from limit import f, features, local
from survey import bounds, enu, outline, scan, touches


def signed(p, ring):
    x, y = p
    inside = False
    distance = math.inf
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1], strict=True):
        if (b > y) != (d > y) and x < a + (y - b) * (c - a) / (d - b):
            inside = not inside
        t = max(
            0,
            min(
                1,
                ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2),
            ),
        )
        distance = min(distance, math.hypot(x - a - t * (c - a), y - b - t * (d - b)))
    return -distance if inside else distance


def run(paths):
    sel = json.loads(Path(__file__).with_name("selection.json").read_bytes())
    origin = sel["origin"]
    (row,) = sel["rows"]
    if (
        row["id"] != "RJSM_B05MainEast"
        or row["enabled"]
        or len(set(p.resolve() for p in paths)) != len(paths)
        or len(paths) < 2
    ):
        raise ValueError("East and all lower tiles required")
    faces = []
    for i, path in enumerate(paths):
        print(i, json.dumps(scan(path, **sel)))
        for kind, pts in features(path):
            if kind == "fac" and touches(
                outline(row), bounds([enu(origin, *p) for p in pts]), 20
            ):
                faces.append((i, pts))
    for i, pts in faces:
        region = bounds([local(p, origin, row) for p in pts])
        if not touches(region, bounds(row["footprint_local_xy_m"]), 8):
            continue
        candidates = []
        for x, y in pts:
            box = [f(x - 0.000023), f(y - 0.000010), f(x + 0.000023), f(y + 0.000010)]
            if not all(
                box[k] < q < box[k + 2] and box[k] < f(q) < box[k + 2]
                for k, q in enumerate((x, y))
            ):
                continue
            if any(
                touches(box, bounds([p]), 0.00003)
                for _, other in faces
                if other is not pts
                for p in other
            ):
                continue
            center = local((x, y), origin, row)
            radius = max(
                math.dist(center, local((u, v), origin, row))
                for u in box[::2]
                for v in box[1::2]
            )
            # Conservative upper bound even across a notch in the concave footprint.
            excess = signed(center, row["footprint_local_xy_m"]) + radius
            if excess <= row["uncertainty_m"]:
                candidates.append((excess, box))
        result = dict(
            tile=i, local_bounds_m=[round(v) for v in region], isolated=len(candidates)
        )
        if candidates:
            gap, box = min(candidates)
            result.update(
                inside=gap < 0,
                outside_upper_m=math.ceil(max(0, gap) * 100) / 100,
                review_only="/".join(f"{v:.10f}" for v in box),
            )
        print(json.dumps(result))


if __name__ == "__main__":
    run(list(map(Path, sys.argv[1:])))
