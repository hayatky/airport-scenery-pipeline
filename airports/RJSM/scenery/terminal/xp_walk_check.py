"""Measure the exported XP alternative. Compare every non-walk primitive."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from shapely import LineString, Polygon, box, union_all

route = LineString([(-16.65, -15.08), (-16.65, -18), (16.65, -18), (16.65, -15.08)])
lane = route.buffer(0.75, cap_style="flat")
expected = {
    "guide": union_all(
        [
            box(-16.35, -18.15, 16.35, -17.85),
            *[box(x - 0.15, -17.7, x + 0.15, -15.08) for x in (-16.65, 16.65)],
        ]
    ),
    "warning": union_all(
        [box(x - 0.3, -18.3, x + 0.3, -17.7) for x in (-16.65, 16.65)]
    ),
    "all": box(-33, -20.864, 33, -14.94),
}


def read(folder, lod):
    file = folder / "probe" / f"RJSM_Terminal_LOD{lod}.gltf"
    d = json.loads(file.read_text())
    blob = file.with_suffix(".bin").read_bytes()

    def attr(i):
        a = d["accessors"][i]
        v = d["bufferViews"][a["bufferView"]]
        n = {"VEC2": 2, "VEC3": 3, "VEC4": 4, "SCALAR": 1}[a["type"]]
        dt = np.dtype(
            {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
        )
        return np.ndarray(
            (a["count"], n),
            dt,
            blob,
            v.get("byteOffset", 0) + a.get("byteOffset", 0),
            strides=(v.get("byteStride", n * dt.itemsize), dt.itemsize),
        )

    hashes = {}
    triangles = {}
    for node in d["nodes"]:
        name = node["name"].removeprefix("RJSM_Terminal_").split("_LOD")[0]
        assert "rotation" not in node and "scale" not in node and name not in hashes
        delta = node.get("translation", [0, 0, 0])
        h = hashlib.sha256(str(delta).encode())
        for prim in d["meshes"][node["mesh"]]["primitives"]:
            data = {k: attr(i) for k, i in prim["attributes"].items()}
            idx = attr(prim["indices"]).reshape(-1, 3)
            h.update(d["materials"][prim["material"]]["name"].encode())
            h.update(idx.tobytes())
            for k in sorted(data):
                h.update(data[k].tobytes())
            xyz = (data["POSITION"] + np.array(delta))[:, [0, 2, 1]] * [1, -1, 1]
            triangles.setdefault(name, []).append(xyz[idx])
            if name == "Walk":
                uv = data["TEXCOORD_0"][idx].mean(axis=1) * 2048
        hashes[name] = h.hexdigest()
    return hashes, {k: np.concatenate(v) for k, v in triangles.items()}, uv


def check(i):
    old, _, _ = read(src, i)
    new, t, uv = read(dst, i)
    assert old.keys() == new.keys() and [k for k in new if old[k] != new[k]] == ["Walk"]
    walk = t["Walk"]
    shapes = {k: [] for k in expected}
    for tri, (u, v) in zip(walk, uv, strict=True):
        if tri[:, 2].min() < 0.1:
            continue
        assert (
            np.max(abs(tri[:, 2] - (0.13 - (tri[:, 1] + 20.864) * 0.0165 / 5.924)))
            < 1e-5
        )
        face = Polygon(tri[:, :2])
        shapes["all"].append(face)
        if 554 < v < 638 and u > 1545:
            shapes["warning" if u < 1795 else "guide"].append(face)
    regions = {}
    for k, faces in shapes.items():
        r = regions[k] = union_all(faces)
        assert abs(sum(f.area for f in faces) - r.area) < 1e-6
        assert r.symmetric_difference(expected[k]).area < 0.0003
    tactile = union_all([regions["guide"], regions["warning"]])
    assert tactile.geom_type == "Polygon" and tactile.buffer(1e-5).covers(route)
    distances = {}
    for k, tris in t.items():
        if k == "Walk":
            continue
        lo, hi = tris.min(axis=1), tris.max(axis=1)
        near = (
            (lo[:, 1] < -15.07999)
            & (hi[:, 1] > -20.864)
            & (hi[:, 2] >= 0.113)
            & (lo[:, 2] < 2.25)
            & (lo[:, 0] < 18)
            & (hi[:, 0] > -18)
        )
        if not near.any():
            continue
        rects = union_all(
            [
                box(a[0] - 1e-7, a[1] - 1e-7, b[0] + 1e-7, b[1] + 1e-7)
                for a, b in zip(lo[near], hi[near], strict=True)
            ]
        )
        distances[k] = [
            round(tactile.distance(rects), 5),
            round(lane.distance(rects), 5),
        ]
        if k in {"ColumnFoot", "Portico", "FootCap", "FootJoint", "Piers", "Mat"}:
            assert tactile.distance(rects) > 0.009
            if k != "Mat":
                assert lane.disjoint(rects)
    return dict(
        lod=i,
        walk_triangles=len(walk),
        other_identical=len(new) - 1,
        route_m=route.length,
        edge_m=20.864 + tactile.bounds[1],
        clearances=distances,
    )


if __name__ == "__main__":
    src, dst = map(Path, sys.argv[1:])
    print(json.dumps([check(i) for i in range(4)], indent=2))
