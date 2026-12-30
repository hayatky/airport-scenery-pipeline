# /// script
# dependencies = ["numpy", "shapely>=2.1", "pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent P2 gate colour trial. Keep the full MS04-native footprint."""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from shapely import constrained_delaunay_triangles, orient_polygons

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ms04"))
from geometry import read

src, out = map(Path, sys.argv[1:])
folder = src / "p2-native/msfs"
target = out / "p2-native/msfs"
name = "P2Gate_asphalt"
g = read(folder, name, 8)
shutil.copytree(folder, target, ignore=shutil.ignore_patterns("probe", name + ".glb"))
rows = json.loads((target / "projected.json").read_text())
row = rows[0]
assert row["name"] == name
before = row["asset"]
after = "RJSM_A01_P2Gate_apronedge"
row.update(asset=after, material="apronedge", texture_repeat_m=16)
lib = target / "project/PackageSources/modelLib"
(lib / before).rename(lib / after)
(lib / after / (before + ".xml")).rename(lib / after / (after + ".xml"))
for file in [lib / after / (after + ".xml"), lib.parent / "scene/placement.xml"]:
    contents = file.read_text()
    assert contents.count(before) == 1
    file.write_text(contents.replace(before, after))
(target / "projected.json").write_text(json.dumps(rows, indent=2))
triangles = [
    [[x, y, (x - 88) / 16, (y + 152) / 16] for x, y in t.exterior.coords[:-1]]
    for t in orient_polygons(constrained_delaunay_triangles(g)).geoms
]
(target.parent / "triangles.json").write_text(json.dumps(triangles))
# Interior strip only. Blend into the existing gravel tone near the drain.
a, b = np.array(
    [
        min(g.exterior.coords, key=lambda p: p[1]),
        max(g.exterior.coords, key=lambda p: p[0]),
    ]
)
u = (b - a) / np.linalg.norm(b - a)
y, x = np.mgrid[:2048, :2048].astype("f")
x = 88 + (x + 0.5) / 128
y = -136 - (y + 0.5) / 128
distance = u[0] * (y - a[1]) - u[1] * (x - a[0])
fade = np.clip(1 - distance / 1.85, 0, 1)
for suffix in ["ALBD", "NORM", "COMP"]:

    def sample(mat, tile, suffix=suffix):
        im = np.asarray(
            Image.open(folder / "maps" / f"RJSM_A01_{mat}_{suffix}.png").convert("RGB"),
            dtype="f",
        )
        return im[
            ((-y / tile % 1) * im.shape[0]).astype(int) % im.shape[0],
            ((x / tile % 1) * im.shape[1]).astype(int) % im.shape[1],
        ]

    asphalt = sample("asphalt", 8)
    gravel = sample("gravel", 9)
    if suffix == "ALBD":
        gravel *= np.array([0.87, 0.88, 0.92], dtype="f")
    data = asphalt + (gravel - asphalt) * (0.52 * fade**2 * (3 - 2 * fade))[:, :, None]
    if suffix == "NORM":
        v = data - 127.5
        data = 127.5 + 127.5 * v / np.linalg.norm(v, axis=2, keepdims=True)
    im = Image.fromarray(np.clip(data, 0, 255).astype("uint8"))
    if suffix == "ALBD":
        im = im.convert("RGBA")
    im.save(target / "maps" / f"RJSM_A01_apronedge_{suffix}.png")
