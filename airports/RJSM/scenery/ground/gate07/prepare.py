# /// script
# dependencies = ["numpy", "pillow", "shapely>=2.1"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Reuse tiled aisle asphalt. Pack only the non-repeating 1.85 m edge."""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from shapely import LineString, constrained_delaunay_triangles, orient_polygons
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ms04"))
from geometry import read

base, full, out = map(Path, sys.argv[1:])
dest = out / "msfs"
gate = read(base, "P2Gate_asphalt", 8)
aisle = read(base, "P2Aisles_asphalt", 8)
a, b = np.array(
    [
        min(gate.exterior.coords, key=lambda p: p[1]),
        max(gate.exterior.coords, key=lambda p: p[0]),
    ]
)
u = (b - a) / np.linalg.norm(b - a)
n = np.array([-u[1], u[0]])
line = LineString([a + 1.85 * n - 2 * u, b + 1.85 * n + 2 * u])
strip, inside = sorted(split(gate, line).geoms, key=lambda p: p.area)
assert strip.distance(line) == 0 and abs(strip.area - 13.38172) < 0.001
out.mkdir(parents=True, exist_ok=False)
shutil.copytree(
    base,
    dest,
    ignore=shutil.ignore_patterns(
        "probe", "P2Gate_asphalt.glb", "P2Aisles_asphalt.glb"
    ),
)
# 128 pixels/m, at least 24 horizontal guard texels. For each column,
# select the four-metre interval centred on the sloped strip, wrapping V.
left = 92.4375
assert min(strip.bounds[0] - left, left + 8 - strip.bounds[2]) > 0.18
y, x = np.mgrid[:512, :1024]
wx = left + (x + 0.5) / 128
wy = -148 - (y + 0.5) / 128
mid = a[1] + (wx - a[0]) * u[1] / u[0] + 0.925 / u[0]
wy += 4 * np.rint((mid - wy) / 4)
xx = np.floor((wx - 88) * 128).astype(int)
yy = np.floor((-136 - wy) * 128).astype(int)
assert xx.min() >= 0 and xx.max() < 2048
# The outer padding can extend south of the original 16 m square.
# Continue the edge tone at the very bottom; the mesh never samples it.
assert wy.min() > -153 and yy.min() >= 0
for suffix in ("ALBD", "COMP", "NORM"):
    src = full / "maps" / f"RJSM_A01_apronedge_{suffix}.png"
    tex = np.asarray(Image.open(src))
    assert tex.shape[:2] == (2048, 2048)
    Image.fromarray(tex[np.minimum(yy, 2047), xx]).save(
        dest / "maps" / f"RJSM_A01_edge07_{suffix}.png"
    )
rows = json.loads((dest / "projected.json").read_text())


def vertex(x, y, edge):
    x, y = float(np.float32(x)), float(np.float32(y))
    return [x, y, (x - left) / 8, (y + 152) / 4] if edge else [x, y, x / 8, y / 8]


for row, parts in zip(rows[:2], [[strip], [aisle, inside]], strict=True):
    edge = row["name"] == "P2Gate_asphalt"
    assert edge or row["name"] == "P2Aisles_asphalt"
    if edge:
        row["material"] = "edge07"
    tris = [
        [vertex(x, y, edge) for x, y in tri.exterior.coords[:-1]]
        for part in parts
        for tri in orient_polygons(constrained_delaunay_triangles(part)).geoms
        if tri.area > 1e-7
    ]
    row.update(
        triangles=len(tris), vertices=len({tuple(pt) for tri in tris for pt in tri})
    )
    (out / (row["name"] + ".json")).write_text(json.dumps(tris))
(dest / "projected.json").write_text(json.dumps(rows, indent=2))
