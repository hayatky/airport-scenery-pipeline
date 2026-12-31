# SPDX-License-Identifier: GPL-3.0-or-later
"""Screen only selected public outlines against a local DSFTool dump. Return counts only."""

import argparse
import json
import math
from pathlib import Path


def enu(origin, lon, lat):
    phi = math.radians(origin["lat"])
    e2 = 0.00669437999014
    w = 1 - e2 * math.sin(phi) ** 2
    return (
        math.radians(lon - origin["lon"]) * 6378137 * math.cos(phi) / math.sqrt(w),
        math.radians(lat - origin["lat"]) * 6378137 * (1 - e2) / w**1.5,
    )


def bounds(points):
    x, y = zip(*points, strict=True)
    return min(x), min(y), max(x), max(y)


def outline(row):
    e, n, z = row["origin_enu_m"]
    h = math.radians(row["heading_deg"])
    c, s = math.cos(h), math.sin(h)
    pts = row["footprint_local_xy_m"]
    if (
        z != 0
        or len(pts) < 3
        or not all(math.isfinite(v) for v in [e, n, h, *[v for p in pts for v in p]])
    ):
        raise ValueError("Invalid footprint")
    return bounds([(e + c * x + s * y, n - s * x + c * y) for x, y in pts])


def touches(a, b, pad=0):
    return all(a[i] <= b[i + 2] + pad and b[i] <= a[i + 2] + pad for i in (0, 1))


def scan(path, origin, rows):
    boxes = {r["id"]: (outline(r), r["uncertainty_m"]) for r in rows}
    counts = {
        k: dict(fac=0, near_fac=0, obj_origin=0, near_obj_origin=0) for k in boxes
    }

    def hit(box, key):
        for name, (region, pad) in boxes.items():
            if touches(region, box):
                counts[name][key] += 1
            elif touches(region, box, pad):
                counts[name]["near_" + key] += 1

    defs = []
    points = None
    end = ""
    with path.open(encoding="utf-8-sig", errors="replace") as stream:
        for line in stream:
            r = line.split()
            if not r:
                continue
            end = line.strip()
            if r[0] == "POLYGON_DEF":
                defs.append(line.strip().lower().endswith(".fac"))
            elif r[0] == "BEGIN_POLYGON":
                if points is not None:
                    raise ValueError("nested")
                facade = defs[int(r[1])]
                points = []
            elif r[0] == "POLYGON_POINT" and facade:
                points.append(enu(origin, float(r[1]), float(r[2])))
            elif r[0] == "END_POLYGON":
                if facade:
                    hit(bounds(points), "fac")
                points = None
            elif r[0] in ("OBJECT", "OBJECT_MSL", "OBJECT_AGL"):
                hit(bounds([enu(origin, float(r[2]), float(r[3]))]), "obj_origin")
    if end != "# Result code: 0" or points is not None:
        raise ValueError("incomplete dump")
    return counts


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("selection", type=Path)
    cli.add_argument("dump", type=Path, nargs="+")
    args = cli.parse_args()
    selection = json.loads(args.selection.read_text())
    for i, p in enumerate(args.dump):
        print(i, json.dumps(scan(p, **selection)))
