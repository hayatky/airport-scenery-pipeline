import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def load(root, i):
    file = root / "probe" / f"RJSM_Terminal_LOD{i}.gltf"
    d = json.loads(file.read_text())
    buf = file.with_suffix(".bin").read_bytes()

    def get(idx):
        a = d["accessors"][idx]
        v = d["bufferViews"][a["bufferView"]]
        tp = np.dtype({5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]])
        n = {"VEC3": 3, "VEC4": 4, "VEC2": 2, "SCALAR": 1}[a["type"]]
        return np.ndarray(
            (a["count"], n),
            tp,
            buf,
            v.get("byteOffset", 0) + a.get("byteOffset", 0),
            strides=(v.get("byteStride", tp.itemsize * n), tp.itemsize),
        )

    data = {}
    for node in d["nodes"]:
        name = node.pop("name")
        mesh = d["meshes"][node.pop("mesh")]
        assert name not in data and len(mesh["primitives"]) == 1
        p = mesh["primitives"][0]
        assert p.get("mode", 4) == 4
        idx = get(p["indices"]).ravel()
        attrs = {k: get(v)[idx] for k, v in p["attributes"].items()}
        assert set(attrs) == {"POSITION", "TANGENT", "TEXCOORD_0", "NORMAL"}
        data[name] = (node, p["material"], attrs)
    return data, {k: d[k] for k in ("materials", "textures", "images", "samplers")}


a, b = map(Path, sys.argv[1:])
for img in (a / "textures").glob("*.png"):
    assert img.read_bytes() == (b / "textures" / img.name).read_bytes()
for img in (a / "probe").glob("*.png"):
    x, y = Image.open(img), Image.open(b / "probe" / img.name)
    assert x.size == y.size and x.mode == y.mode and x.tobytes() == y.tobytes()
print("images equal")
for i in range(4):
    old, m = load(a, i)
    new, n = load(b, i)
    assert m == n and old.keys() == new.keys()
    peaks = {}
    total = 0
    for k, (x, mat, attrs) in old.items():
        y, mat2, attrs2 = new[k]
        assert x == y and mat == mat2
        for key, v in attrs.items():
            assert v.shape == attrs2[key].shape
            delta = np.abs(v - attrs2[key])
            assert np.isfinite(delta).all()
            peaks[key] = max(peaks.get(key, 0), float(delta.max()))
        total += len(attrs["TANGENT"])
    print(i, len(old), total, peaks, flush=True)
    assert max(peaks.values()) < 1e-5
