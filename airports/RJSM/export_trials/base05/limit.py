# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only inspection. Return no DSF lines, library paths or model data."""

import json
import math
import struct
import sys
from pathlib import Path

from survey import bounds, enu, outline, scan, touches


def f(v):
    return struct.unpack("<f", struct.pack("<f", v))[0]


def features(path):
    defs = []
    objs = []
    poly = None
    with path.open(encoding="utf-8-sig", errors="replace") as stream:
        for line in stream:
            r = line.lower().split()
            if not r:
                continue
            if r[0] == "object_def":
                objs.append("hangar" in line.lower())
            elif r[0] == "polygon_def":
                defs.append(r[-1].endswith(".fac"))
            elif r[0] == "begin_polygon":
                poly = [] if defs[int(r[1])] else None
            elif r[0] == "polygon_point" and poly is not None:
                poly.append(tuple(map(float, r[1:3])))
            elif r[0] == "end_polygon" and poly is not None:
                yield "fac", poly
                poly = None
            elif r[0] in ("object", "object_agl", "object_msl"):
                yield (
                    ("hangar" if objs[int(r[1])] else "other"),
                    [tuple(map(float, r[2:4]))],
                )


def local(p, origin, trial):
    x, y = enu(origin, *p)
    a, b, _ = trial["origin_enu_m"]
    t = math.radians(trial["heading_deg"])
    c, s = math.cos(t), math.sin(t)
    return c * (x - a) - s * (y - b), s * (x - a) + c * (y - b)


def proposal(points, others, origin, trial):
    left, bottom, right, top = bounds(trial["footprint_local_xy_m"])
    if {tuple(p) for p in trial["footprint_local_xy_m"]} != {
        (i, j) for i in (left, right) for j in (bottom, top)
    }:
        raise ValueError("Rectangular trial footprint required")
    for x, y in points:
        a, b = local((x, y), origin, trial)
        if not (left <= a <= right and bottom <= b <= top):
            continue
        box = [f(x - 0.000023), f(y - 0.000010), f(x + 0.000023), f(y + 0.000010)]
        if any(
            not (left <= u <= right and bottom <= v <= top)
            for u, v in [
                local((i, j), origin, trial) for i in box[::2] for j in box[1::2]
            ]
        ):
            continue
        if not all(
            box[i] < v < box[i + 2] and box[i] < f(v) < box[i + 2]
            for i, v in enumerate((x, y))
        ):
            continue
        if not any(touches(box, bounds([p]), 0.00003) for pts in others for p in pts):
            return "/".join(f"{v:.10f}" for v in box)
    return None


def run(selection, paths):
    origin = selection["origin"]
    target = (
        "RJSM_B05MainGable"
        if len(selection["rows"]) == 1
        and selection["rows"][0]["id"] == "RJSM_B05MainGable"
        else "RJSM_B05MainArc"
    )
    (trial,) = [r for r in selection["rows"] if r["id"] == target]
    nearby = []
    for k, path in enumerate(paths):
        print(k, json.dumps(scan(path, **selection)))
        for kind, pts in features(path):
            if touches(outline(trial), bounds([enu(origin, *p) for p in pts]), 20):
                nearby.append((k, kind, pts))
    for i, (k, kind, pts) in enumerate(nearby):
        if kind == "other":
            continue
        box = bounds([local(p, origin, trial) for p in pts])
        same = [
            q
            for j, (_, typ, q) in enumerate(nearby)
            if i != j and (typ == "fac") == (kind == "fac")
        ]
        print(
            json.dumps(
                dict(
                    tile=k,
                    type=kind,
                    local_bounds_m=[round(v) for v in box],
                    review_only=proposal(pts, same, origin, trial),
                )
            )
        )


if __name__ == "__main__":
    paths = list(map(Path, sys.argv[2:]))
    if len(set(p.resolve() for p in paths)) < 2:
        raise ValueError("Require Global Airports and all lower tiles")
    run(json.loads(Path(sys.argv[1]).read_text()), paths)
