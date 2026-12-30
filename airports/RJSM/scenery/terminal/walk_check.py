"""Read exported walk triangles independently and compare with ground F02 handoff."""

import json
import struct
import sys
from pathlib import Path

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

root = Path(sys.argv[1]) / "probe"


def audit(lod):
    d = json.loads((root / f"RJSM_Terminal_LOD{lod}.gltf").read_text())
    buf = (root / d["buffers"][0]["uri"]).read_bytes()

    def read(i):
        a = d["accessors"][i]
        v = d["bufferViews"][a["bufferView"]]
        off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        fmt = (
            "<"
            + {5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]
            * {"SCALAR": 1, "VEC3": 3, "VEC2": 2}[a["type"]]
        )
        return [
            struct.unpack_from(
                fmt, buf, off + j * v.get("byteStride", struct.calcsize(fmt))
            )
            for j in range(a["count"])
        ]

    def part(key):
        n = next(n for n in d["nodes"] if n["name"] == f"RJSM_Terminal_{key}_LOD{lod}")
        prim = d["meshes"][n["mesh"]]["primitives"][0]
        dx, dz, dy = n.get("translation", [0, 0, 0])
        return [
            (x + dx, -y - dy, z + dz)
            for x, z, y in read(prim["attributes"]["POSITION"])
        ], prim

    pts, p = part("Walk")
    uv = read(p["attributes"]["TEXCOORD_0"])
    idx = [x[0] for x in read(p["indices"])]
    areas = {"warning": [], "guide": [], "all": []}
    for k in range(0, len(idx), 3):
        ids = idx[k : k + 3]
        if min(pts[i][2] for i in ids) < 0.1:
            continue
        tri = Polygon([pts[i][:2] for i in ids])
        areas["all"].append(tri)
        for i in ids:
            _, y, z = pts[i]
            assert abs(z - (0.13 - (y + 20.864) * 0.0165 / 5.924)) < 0.00001
        u, v = [sum(uv[i][j] for i in ids) * 2048 / 3 for j in (0, 1)]
        if 554 < v < 638 and u > 1545:
            areas["warning" if u < 1795 else "guide"].append(tri)
    cols, _ = part(["ColumnFoot", "ColumnFoot", "Portico", "Piers"][lod])
    limits = {}
    for name, ref in {
        "warning": unary_union(
            [box(a, -20.78, a + 2.4, -20.18) for a in (-17.85, 15.45)]
        ),
        "guide": unary_union([box(a, -20.18, a + 0.3, -15.08) for a in (-16.8, 16.5)]),
        "all": box(-33, -20.864, 33, -14.94),
    }.items():
        mesh = unary_union(areas[name])
        assert abs(mesh.area - sum(t.area for t in areas[name])) < 1e-6
        assert mesh.symmetric_difference(ref).area < 0.0003, (
            name,
            mesh.bounds,
            mesh.area,
        )
        assert mesh.hausdorff_distance(ref) < 0.00001
        if name == "all":
            continue
        limits[name] = []
        for region in sorted(mesh.geoms, key=lambda g: g.bounds[0]):
            a, b, c, e = region.bounds
            gap = min(max(a - x, x - c, 0) for x, _, _ in cols)
            assert gap >= (0.22499 if name == "warning" else 1.27499)
            limits[name].append(
                dict(
                    xy=[round(v, 6) for v in (a, b, c, e)],
                    z=[round(0.13 - (y + 20.864) * 0.0165 / 5.924, 6) for y in (b, e)],
                    column_x=round(gap, 6),
                )
            )
    return limits


print(json.dumps([audit(i) for i in range(4)], indent=2))
