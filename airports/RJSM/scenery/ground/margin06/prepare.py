# /// script
# dependencies = ["numpy", "shapely>=2.1", "pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Local P1 setback only. Work on a copy of the fixed MS04 input."""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from shapely import Polygon, constrained_delaunay_triangles, orient_polygons

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ms04"))
from geometry import read

src, out = map(Path, sys.argv[1:])
old = src / "p1/msfs"
dest = out / "p1/msfs"
out.mkdir(parents=True, exist_ok=False)
g = read(old, "P1Margin")
change = {(0.5, -92.85): (0.32, -92.32), (-2, -94.65): (-2, -94.32)}
coords = [
    change.get((round(x, 2), round(y, 2)), (x, y)) for x, y in g.exterior.coords[:-1]
]
candidate = Polygon(coords)
assert candidate.is_valid and g.covers(candidate)
assert (
    candidate.intersection(read(src / "access/msfs", "TerminalDrive_asphalt")).area
    < 0.001
)
print(
    "before/after area, maximum setback m",
    g.area,
    candidate.area,
    g.hausdorff_distance(candidate),
)
shutil.copytree(old, dest, ignore=shutil.ignore_patterns("probe", "P1Margin.glb"))
triangles = [
    [[x, y, (x + 20) / 32, (y + 108) / 32] for x, y in t.exterior.coords[:-1]]
    for t in orient_polygons(constrained_delaunay_triangles(candidate)).geoms
    if t.area > 1e-6
]
rows = json.loads((dest / "projected.json").read_text())
assert len(triangles) == rows[-1]["triangles"] and len(coords) == rows[-1]["vertices"]
(dest.parent / "triangles.json").write_text(json.dumps(triangles, indent=2))
# Keep the upper boundary paved. Curl the shoulder back into the end of the loop.
y, x = np.mgrid[:1024, :1024].astype("f")
x = (x + 0.5) / 32 - 20
y = -76 - (y + 0.5) / 32


def smooth(t):
    return np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


t = smooth((x + 4) / 7.5)
dist = (0.5 * x - 90.9 - y) / 1.118 + 1.48 * t
rim = smooth((x + 6) / 3) * smooth((0.39085 * x - 88.835 - y) / 0.6)
limit = smooth((x - 2.15) / 1.35)
joint = np.mod((x + 0.5 * y) / 1.118, 1.05) < 0.035
for suffix in ["ALBD", "NORM", "COMP"]:

    def sample(name, tile, suffix=suffix):
        a = np.asarray(
            Image.open(old / "maps" / f"RJSM_F02_{name}_{suffix}.png").convert("RGB"),
            dtype="f",
        )
        return a[
            ((-y / tile % 1) * a.shape[0]).astype(int) % a.shape[0],
            ((x / tile % 1) * a.shape[1]).astype(int) % a.shape[1],
        ]

    asphalt = sample("asphalt", 8)
    grass = sample("grass", 6)
    curb = sample("curb", 1)
    if suffix == "ALBD":
        curb *= np.where(joint, 0.65, 0.86)[:, :, None]
        grass *= np.array([0.89, 0.83, 0.77], dtype="f")
    shoulder = (
        asphalt + (grass - asphalt) * (0.60 * smooth((dist - 0.1) * 3))[:, :, None]
    )
    band = smooth((0.14 - abs(dist - 0.15)) / 0.06) * (1 - limit)
    shoulder += (curb - shoulder) * band[:, :, None]
    path = dest / "maps" / f"RJSM_F02_shoulder_{suffix}.png"
    original = np.asarray(Image.open(path).convert("RGB"), dtype="f")
    data = original + (shoulder - original) * rim[:, :, None]
    if suffix == "NORM":
        vec = data - 127.5
        data = np.where(
            (rim > 0)[:, :, None],
            127.5 + 127.5 * vec / np.linalg.norm(vec, axis=2, keepdims=True),
            original,
        )
    image = Image.fromarray(np.clip(data, 0, 255).astype("uint8"))
    if suffix == "ALBD":
        image = image.convert("RGBA")
    image.save(path)
