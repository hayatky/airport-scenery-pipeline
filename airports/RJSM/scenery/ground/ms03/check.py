# /// script
# dependencies=["numpy","shapely>=2.1"]
# ///
"""Compare exported GLBs and placement against the frozen P1 input."""

import json
import struct
import sys
from pathlib import Path

import numpy as np
from shapely import Polygon, union_all

src, out = map(Path, sys.argv[1:])
base = src / "msfs"
dest = out / "p1/msfs"


def read(name):
    data = (dest / "projected" / (name + ".glb")).read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    d = json.loads(data[20 : 20 + n])

    def arr(i, fmt):
        a = d["accessors"][i]
        b = d["bufferViews"][a["bufferView"]]
        return np.ndarray(
            (a["count"],),
            dtype=fmt,
            buffer=data,
            offset=28 + n + b.get("byteOffset", 0) + a.get("byteOffset", 0),
            strides=(b.get("byteStride", np.dtype(fmt).itemsize),),
        )

    p = d["meshes"][0]["primitives"][0]
    a = p["attributes"]
    xyz = arr(a["POSITION"], "(3,)<f4").astype(float)
    xy = xyz[:, [0, 2]] * [1, -1]
    uv = arr(a["TEXCOORD_0"], "(2,)<f4")
    assert np.max(abs(xyz[:, 1])) == 0
    assert np.allclose(uv, xy * [1 / 8, -1 / 8] + [0, 1], atol=1e-5), (
        name,
        xy[:3],
        uv[:3],
    )
    i = p["indices"]
    idx = arr(
        i, {5121: "u1", 5123: "<u2", 5125: "<u4"}[d["accessors"][i]["componentType"]]
    ).reshape(-1, 3)
    parts = [Polygon(t) for t in xy[idx]]
    g = union_all(parts)
    assert abs(g.area - sum(t.area for t in parts)) < 0.001
    return g


patch = read("P1Margin")
loop = read("Loop_asphalt")
lot = read("P1_asphalt")
overlap = patch.intersection(loop.union(lot)).area
print("overlap m2", overlap)
assert overlap < 0.001
tris = json.loads((dest.parent / "triangles.json").read_text())
assert (
    patch.symmetric_difference(
        union_all([Polygon([a[:2] for a in t]) for t in tris])
    ).area
    < 0.001
)
rows = json.loads((dest / "projected.json").read_text())
orig = json.loads((base / "projected.json").read_text())
assert len(rows) == 27 and rows[:-1] == orig[:-1]
assert rows[-1] == dict(
    orig[-1],
    asset="RJSM_F02_P1Margin_asphalt",
    material="asphalt",
    triangles=len(tris),
    vertices=len({tuple(v) for t in tris for v in t}),
)
assert len(json.loads((dest / "furniture.json").read_text())) == 227
for f in base.rglob("*"):
    if (
        not f.is_file()
        or "probe" in f.relative_to(base).parts
        or "RJSM_MS02_" in str(f.relative_to(base))
        or f.name in ("projected.json", "P1Margin.glb")
    ):
        continue
    assert (
        f.read_bytes().replace(orig[-1]["asset"].encode(), rows[-1]["asset"].encode())
        == (dest / f.relative_to(base)).read_bytes()
    ), f
bins = list((dest / "probe").glob("*/*.bin"))
assert len(bins) == 47
for f in bins:
    if "P1Margin" not in f.name:
        assert f.read_bytes() == (base / f.relative_to(dest)).read_bytes()
files = [
    p
    for p in dest.rglob("*")
    if p.is_file() and "probe" not in p.relative_to(dest).parts
]
assert len(files) == 124
print(
    "PASS 124 files, 27 projected, 227 placements, 46 unchanged binaries, matching asphalt UV, triangles",
    len(tris),
)
