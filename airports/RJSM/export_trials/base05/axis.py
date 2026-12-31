# SPDX-License-Identifier: GPL-3.0-or-later
"""Match actual OBJ8 vertices to named glTF points and project both in local east/north."""

import json
import math
import struct
import sys
import xml.etree.ElementTree as ET
from itertools import product
from pathlib import Path

from airports.RJSM.export_trials.base05.survey import enu


def vertices(path):
    d = json.loads(path.read_bytes())
    buffers = [(path.parent / b["uri"]).read_bytes() for b in d["buffers"]]
    for n in d["nodes"]:
        if "mesh" not in n:
            continue
        assert (
            not any(k in n for k in ("matrix", "children"))
            and n.get("rotation", [0, 0, 0, 1]) == [0, 0, 0, 1]
            and n.get("scale", [1, 1, 1]) == [1, 1, 1]
        )
        shift = n.get("translation", [0, 0, 0])
        for p in d["meshes"][n["mesh"]]["primitives"]:
            a = d["accessors"][p["attributes"]["POSITION"]]
            v = d["bufferViews"][a["bufferView"]]
            assert a["componentType"] == 5126 and a["type"] == "VEC3"
            for i in range(a["count"]):
                off = (
                    a.get("byteOffset", 0)
                    + v.get("byteOffset", 0)
                    + i * v.get("byteStride", 12)
                )
                xyz = struct.unpack_from("<fff", buffers[v["buffer"]], off)
                yield n["name"], tuple(q + s for q, s in zip(xyz, shift, strict=True))


def key(p):
    return tuple(round(v * 1000) for v in p)


def compare(run, model, xml):
    (obj,) = (run / "xp/Custom Scenery").glob("*/objects/RJSM_B05MainArc_Opaque.obj")
    vt = []
    idx = []
    for line in obj.read_text().splitlines():
        r = line.split()
        if r[0] == "VT":
            vt.append(tuple(map(float, r[1:4])))
        elif r[0].startswith("IDX"):
            idx.extend(map(int, r[1:]))
        elif r[0] == "TRIS":
            start, size = map(int, r[1:])
            break
    points = {key(vt[i]): vt[i] for i in idx[start : start + size]}
    (row,) = [
        r.split()
        for r in (run / "xp/decoded.txt").read_text().splitlines()
        if r.startswith("OBJECT ")
    ]
    lon, lat, xh = map(float, row[2:])
    (m,) = ET.parse(xml).getroot().findall("SceneryObject")
    mh = float(m.get("heading"))
    de, dn = enu(dict(lat=float(m.get("lat")), lon=float(m.get("lon"))), lon, lat)

    def world(p, xp):
        x, y, z = p
        h = math.radians(xh if xp else mh)
        if xp:
            return (
                de + x * math.cos(h) - z * math.sin(h),
                dn - x * math.sin(h) - z * math.cos(h),
                y,
            )
        return (
            -x * math.cos(h) + z * math.sin(h),
            x * math.sin(h) + z * math.cos(h),
            y,
        )

    pairs = {}
    worst = 0
    for name, p in vertices(model):
        cell = key(p)
        q = min(
            (
                points[k]
                for k in product(*(range(v - 1, v + 2) for v in cell))
                if k in points
            ),
            key=lambda t: math.dist(p, t),
        )
        assert math.dist(q, p) < 0.0001
        a, b = world(q, True), world(p, False)
        worst = max(worst, math.dist(a, b))
        pairs.setdefault(name, []).append((a, b))
    assert worst < 0.05
    print("XP, MS headings", xh, mh, "origin EN delta", de, dn, "worst (m)", worst)
    for part in ("Leaves", "ServiceDoor", "Gasket"):
        results = pairs[f"RJSM_B05MainArc_{part}_LOD0"]

        def center(pts):
            return tuple(
                round((min(v) + max(v)) / 2, 4) for v in zip(*pts, strict=True)
            )

        print(
            part,
            len(results),
            "XP, MS ENU",
            *[center(ps) for ps in zip(*results, strict=True)],
        )


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:]))
