# SPDX-License-Identifier: GPL-3.0-or-later
"""Screen proposed ground overlap in metres. No sim or imagery is read."""

import argparse
import json
import math
from pathlib import Path

cli = argparse.ArgumentParser()
cli.add_argument("layers", type=Path)
cli.add_argument("placements", type=Path, nargs="+")
args = cli.parse_args()
layout = json.loads((Path(__file__).resolve().parents[3] / "layout.json").read_text())
origin = layout["origin"]


def edges(poly):
    return zip(poly, poly[1:] + poly[:1], strict=True)


def axis_clearance(a, b):
    # For convex footprints, each positive projection gap bounds distance below.
    gaps = []
    for p, q in [*edges(a), *edges(b)]:
        dx, dy = q[0] - p[0], q[1] - p[1]

        def interval(poly, dx=dx, dy=dy):
            vals = [(x * dy - y * dx) / math.hypot(dx, dy) for x, y in poly]
            return min(vals), max(vals)

        left, right = interval(a)
        low, high = interval(b)
        gaps.extend([low - right, left - high])
    return max(gaps)


def footprint(row):
    e, n, _z = row["origin_enu_m"]
    angle = math.radians(row["heading_deg"])
    c, s = math.cos(angle), math.sin(angle)
    return [
        (e + x * c + y * s, n - x * s + y * c) for x, y in row["footprint_local_xy_m"]
    ]


buildings = [r for path in args.placements for r in json.loads(path.read_text())]
assert len(set(r["id"] for r in buildings)) == len(buildings)
for row in json.loads(args.layers.read_text()):
    plane = [
        ((lon - origin["lon"]) * 84512, (lat - origin["lat"]) * 111048)
        for lon, lat in row["lonlat"]
    ]
    print(row["name"])
    for b in buildings:
        gap = axis_clearance(plane, footprint(b))
        print(
            b["id"],
            "projection gap (m)",
            round(gap, 2),
            "allowance",
            b["uncertainty_m"],
        )
        assert gap > b["uncertainty_m"]
    apron = footprint(
        dict(
            origin_enu_m=layout["terminal"]["origin_enu_m"],
            heading_deg=layout["terminal"]["heading_deg"],
            footprint_local_xy_m=layout["ground"]["apron"]["pavement_local_m"],
        )
    )
    assert axis_clearance(plane, apron) > 0
    gaps = []
    for path in layout["ground"]["taxiways"]:
        for p, q in zip(path["xy"][:-1], path["xy"][1:], strict=True):
            gaps.append(axis_clearance(plane, [p, q]) - path["width_m"] / 2)
    print("nominal taxiway gap (m)", round(min(gaps), 2))
    assert min(gaps) > 0
