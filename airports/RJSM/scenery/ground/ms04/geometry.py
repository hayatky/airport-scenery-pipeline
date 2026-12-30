import json
import struct

import numpy as np
from shapely import Polygon, union_all


def read(dest, name, tile=None):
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
    assert tile is None or np.allclose(
        uv, xy * [1 / tile, -1 / tile] + [0, 1], atol=1e-5
    ), (
        name,
        xy[:3],
        uv[:3],
    )
    if name == "P1Margin" and (dest / "maps/RJSM_F02_shoulder_ALBD.png").exists():
        assert np.allclose(uv, (xy * [1, -1] + [20, -76]) / 32, atol=1e-6)
    i = p["indices"]
    idx = arr(
        i, {5121: "u1", 5123: "<u2", 5125: "<u4"}[d["accessors"][i]["componentType"]]
    ).reshape(-1, 3)
    parts = [Polygon(t) for t in xy[idx]]
    g = union_all(parts)
    assert abs(g.area - sum(t.area for t in parts)) < 0.001
    return g
