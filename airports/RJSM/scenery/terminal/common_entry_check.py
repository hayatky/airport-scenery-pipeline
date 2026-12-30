"""Test two door sections and the unobstructed approaches in neutral glTF."""

import json
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np
from shapely import Polygon, box, union_all
from xp_walk_check import read

expected = {
    "warning": union_all([box(a, -20.78, a + 2.4, -20.18) for a in (-17.85, 15.45)]),
    "guide": union_all([box(a, -20.18, a + 0.3, -15.08) for a in (-16.8, 16.5)]),
    "all": box(-33, -20.864, 33, -14.94),
}


def section(mesh, x):
    # Sample upper surfaces along one constant-X vertical plane.
    out = []
    for tri in mesh[(mesh[:, :, 0].min(1) < x) & (mesh[:, :, 0].max(1) > x)]:
        if np.cross(tri[1] - tri[0], tri[2] - tri[0])[2] <= 1e-10:
            continue
        pts = []
        for a, b in zip(tri, np.roll(tri, 1, axis=0), strict=True):
            if min(a[0], b[0]) < x < max(a[0], b[0]):
                pts.append(a + (b - a) * ((x - a[0]) / (b[0] - a[0])))
        if len(pts) == 2:
            a, b = sorted(pts, key=lambda v: v[1])
            out.append([a[1], a[2], b[1], b[2]])
    return sorted(out)


def inspect(old, new, i):
    base, t0, original_uv = read(old, i)
    now, t, uv = read(new, i)
    changed = {k for k in now if now[k] != base.get(k)}
    assert base.keys() <= now.keys()
    # The road-side lip, warning panels, their heights and all UVs stay fixed.
    assert np.array_equal(original_uv, uv)
    mask = t0["Walk"][:, :, 1] < -20.1799
    assert np.array_equal(t0["Walk"][mask], t["Walk"][mask])
    if i < 2:
        ribbon = t["QueueRibbon"]
        west = ribbon[ribbon[:, :, 0].min(axis=1) < -18]
        assert west[:, :, 0].max() < -18.39
        east = ribbon[
            (ribbon[:, :, 0].min(axis=1) > -16) & (ribbon[:, :, 0].max(axis=1) < -15)
        ]
        assert np.allclose(east.min(axis=(0, 1))[:2], [-15.5495, -10.94])
        assert np.allclose(east.max(axis=(0, 1))[:2], [-15.5305, -9.31])
    assert changed <= {
        "QueueStand",
        "QueueBase",
        "QueueCollar",
        "QueueHead",
        "QueueStandFoot",
        "QueueRibbon",
        "Walk",
        "Mat",
        "DoorStep",
        "SlidingRail",
        "FloorBand",
        "Terrazzo",
    }
    surfaces = {k: [] for k in expected}
    for tri, (u, v) in zip(t["Walk"], uv, strict=True):
        if tri[:, 2].min() < 0.1:
            continue
        face = Polygon(tri[:, :2])
        surfaces["all"].append(face)
        if 554 < v < 638 and u > 1545:
            surfaces["warning" if u < 1795 else "guide"].append(face)
    for k, faces in surfaces.items():
        union = union_all(faces)
        assert abs(sum(f.area for f in faces) - union.area) < 1e-6
        assert union.symmetric_difference(expected[k]).area < 0.0003
    result = {"lod": i, "changed": sorted(changed)}
    for x in (-16.65, 16.65):
        info = {}
        for dx in [-0.74, -0.51, 0.023, 0.51, 0.74]:
            parts = [p for p in section(t["Walk"], x + dx) if p[2] > -17.17999]
            assert parts and all(
                abs(a[2] - b[0]) < 1e-5 and abs(a[3] - b[1]) < 1e-5
                for a, b in pairwise(parts)
            )
            assert abs(parts[-1][2] + 14.94) < 1e-5
            if i < 3:
                assert abs(parts[-1][3] - 0.154) < 1e-5
                inside = section(t["Terrazzo"], x + dx)[0]
                assert (
                    abs(inside[0] - parts[-1][2]) < 1e-5
                    and abs(inside[1] - parts[-1][3]) < 1e-5
                )
            if i < 2:
                mat = section(t["Mat"], x + dx)
                assert bool(mat) == (abs(dx) > 0.16)
                for a, z, b, h in mat:
                    for y, val in [(a, z), (b, h)]:
                        line = next(r for r in parts if r[0] - 1e-6 <= y <= r[2] + 1e-6)
                        assert (
                            abs(val - np.interp(y, line[::2], line[1::2]) - 0.003)
                            < 1e-5
                        )
                seal = t["DoorStep"]
                seal = seal[abs(seal[:, 0, 0] - x) < 2]
                assert seal[:, :, 2].min() < 0.153 and seal[:, :, 2].max() > 0.176
                assert seal[:, :, 1].min() > -15.14 and seal[:, :, 1].max() < -15.06
            if dx == 0.023:
                info["approach"] = parts
                if i < 2:
                    info["old_sill"] = section(t0["DoorStep"], x + dx)
                    info["seal"] = section(t["DoorStep"], x + dx)
        if i < 3:
            segments = [(-18, -8.25 if x < 0 else -11, x, x)]
            if i == 2:
                # Fixed glazing in simplified LOD2.
                segments = [(-18, -14.94, x, x), (-14.89, -11, x, x)]
            for k, tri in t.items():
                if k in {
                    "AutomaticGlass",
                    "SlidingRail",
                    "DoorStep",
                    "DoorDecals",
                    "LobbySkids",
                }:
                    continue
                lo, hi = tri.min(1), tri.max(1)
                for y0, y1, x0, x1 in segments:
                    hit = (
                        (lo[:, 0] < max(x0, x1) + 0.75)
                        & (hi[:, 0] > min(x0, x1) - 0.75)
                        & (hi[:, 1] > y0)
                        & (lo[:, 1] < y1)
                        & (hi[:, 2] > 0.16)
                        & (lo[:, 2] < 2.15)
                    )
                    assert not hit.any(), (i, x, k)
        result[str(x)] = info
    return result


a, b = map(Path, sys.argv[1:])
print(json.dumps([inspect(a, b, i) for i in range(4)], indent=2))
