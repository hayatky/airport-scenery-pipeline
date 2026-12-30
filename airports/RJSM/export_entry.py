# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify XP entry sections and tactile coverage on the exported OBJ8 triangles."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from shapely import Polygon, union_all

from airports.RJSM.scenery.terminal.xp_walk_check import expected, read


def inspect(folder, source):
    (obj,) = (folder / "off").rglob("*_Trim.obj")
    lines = [s.split() for s in obj.read_text().splitlines() if s.strip()]
    vt = np.array([list(map(float, r[1:])) for r in lines if r[0] == "VT"])
    xyz = vt[:, [0, 2, 1]] * [1, -1, 1]
    uv = vt[:, [6, 7]] * [2048, -2048] + [0, 2048]
    ids = np.array([int(i) for r in lines if r[0].startswith("IDX") for i in r[1:]])
    spans = [tuple(map(int, r[1:])) for r in lines if r[0] == "TRIS"]
    assert len(spans) == 4
    for path in (folder / "off").rglob("*.obj"):
        (name,) = [
            s.split()[1]
            for s in path.read_text().splitlines()
            if s.startswith("TEXTURE_LIT ")
        ]
        lit = Image.open(path.parent / name).convert("RGB")
        original = Image.open(
            source / "textures" / name.replace("_LIT", "_Emissive")
        ).convert("RGB")
        assert lit.size == original.size and lit.tobytes() == original.tobytes()
        print(name, lit.getextrema())
        if path == obj:
            trim = np.asarray(lit)
    for i, (start, count) in enumerate(spans):
        idx = ids[start : start + count].reshape(-1, 3)
        pos = xyz[idx]
        subset = (
            (pos[:, :, 2].min(1) > 0.10)
            & (pos[:, :, 2].max(1) < 0.16)
            & (pos[:, :, 1].max(1) < -14.939)
        )
        idx = idx[subset]
        # Identify the authored walk independently of merged OBJ draw ordering.
        _, mesh, _ = read(source, i)

        def key(tri):
            return tuple(sorted(tuple(v) for v in tri.round(5)))

        floor_faces = {key(t) for t in pos[pos[:, :, 2].max(1) < 0.30]}
        for part in ("DoorStep", "Mat", "Terrazzo"):
            if part in mesh:
                assert {key(t) for t in mesh[part]} <= floor_faces, part
        walk = {key(t) for t in mesh["Walk"] if t[:, 2].min() > 0.10}
        ids_walk = [t for t in idx if key(xyz[t]) in walk]
        assert len(ids_walk) == len(walk), (len(ids_walk), len(walk))
        surfaces = {k: [] for k in expected}
        samples = []
        for t in ids_walk:
            face = Polygon(xyz[t, :2])
            surfaces["all"].append(face)
            u, v = uv[t].mean(0)
            if 554 < v < 638 and u > 1545:
                surfaces["warning" if u < 1795 else "guide"].append(face)
                samples.append(trim[int(v), int(u)])
        for k, faces in surfaces.items():
            union = union_all(faces)
            print(i, k, union.area, union.symmetric_difference(expected[k]).area)
            assert union.symmetric_difference(expected[k]).area < 0.0003
            assert abs(sum(f.area for f in faces) - union.area) < 1e-6
        assert np.min(samples) > 0
        print("tactile LIT RGB range", np.min(samples, 0), np.max(samples, 0))
        for x in [-16.65, 16.65]:
            pts = xyz[np.unique(ids_walk)]
            ramp = pts[(abs(pts[:, 0] - x) < 1.15) & (pts[:, 1] >= -17.70001)]
            for y, z in [(-17.70, 0.12118737), (-15.08, 0.154), (-14.94, 0.154)]:
                at = ramp[abs(ramp[:, 1] - y) < 1e-5]
                assert len(at) and np.max(abs(at[:, 2] - z)) < 1e-5, (i, x, y, at)
            assert (
                np.max(
                    abs(
                        ramp[:, 2]
                        - np.interp(ramp[:, 1], [-17.70, -15.08], [0.12118737, 0.154])
                    )
                )
                < 1e-5
            )
            print(i, x, "slope %", 100 * (0.154 - ramp[:, 2].min()) / 2.62)
    a, b = [
        json.loads((folder / (m + "-files.json")).read_text()) for m in ("off", "on")
    ]
    assert a.keys() == b.keys() and [Path(k).suffix for k in a if a[k] != b[k]] == [
        ".dsf"
    ]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--input", type=Path, required=True)
    args = cli.parse_args()
    inspect(args.folder, args.input)
