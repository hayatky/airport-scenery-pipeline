"""Check every upper Walk triangle corner, including UVs and tangents."""

import json
import sys
from pathlib import Path

import numpy as np


def surface(folder, i):
    p = folder / f"probe/RJSM_Terminal_LOD{i}.gltf"
    doc = json.loads(p.read_text())
    buf = p.with_suffix(".bin").read_bytes()

    def attr(idx):
        a = doc["accessors"][idx]
        v = doc["bufferViews"][a["bufferView"]]
        dtype = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        width = {"VEC4": 4, "VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        sz = np.dtype(dtype).itemsize
        return np.ndarray(
            (a["count"], width),
            dtype,
            buf,
            v.get("byteOffset", 0) + a.get("byteOffset", 0),
            strides=(v.get("byteStride", sz * width), sz),
        )

    node = next(x for x in doc["nodes"] if "_Walk_LOD" in x["name"])
    (prim,) = doc["meshes"][node["mesh"]]["primitives"]
    indices = attr(prim["indices"]).reshape(-1, 3)
    data = {k: attr(j)[indices] for k, j in prim["attributes"].items()}
    mask = (data["POSITION"][:, :, 1] + node["translation"][1] > 0.08).all(1)
    return node["translation"], {k: v[mask] for k, v in data.items()}


for lod in range(4):
    t, a = surface(Path(sys.argv[1]), lod)
    for root in sys.argv[2:]:
        u, b = surface(Path(root), lod)
        assert t == u and a.keys() == b.keys()
        peaks = {k: float(np.abs(a[k] - b[k]).max()) for k in a}
        print(lod, Path(root).name, len(a["POSITION"]), peaks)
        assert max(peaks.values()) == 0
