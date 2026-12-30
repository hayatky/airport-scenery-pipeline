# /// script
# dependencies = ["numpy","shapely>=2.1","pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Two replacement projected meshes only. Never install the delta alone."""

import json
import shutil
import sys
import uuid
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely import box, constrained_delaunay_triangles, orient_polygons

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ms04"))
from geometry import read

base, other, out = map(Path, sys.argv[1:])
d = out / "msfs"
out.mkdir(parents=True, exist_ok=False)
(d / "projected").mkdir(parents=True)
(d / "maps").mkdir()
for f in ["asobo.py", "export_projected.py"]:
    shutil.copyfile(base / f, d / f)
row = next(
    r
    for r in json.loads((base / "projected.json").read_text())
    if r["name"] == "StaffLot_asphalt"
)
s = read(base, row["name"], 8)
strip = s.intersection(box(-16, -123, -13.75, -115))
core = s.difference(strip)
assert (
    len(strip.exterior.coords) == 5
    and strip.distance(read(base, "StaffPaint_white")) > 10
)
print(
    "strip area, paint distance",
    strip.area,
    strip.distance(read(base, "StaffPaint_white")),
)
y, x = np.mgrid[:1024, :256]
wx = -15.5 + (x + 0.5) / 128
wy = -115 - (y + 0.5) / 128
dist = wx - (-15.118061065673828 - (wy + 115.75) / 18)


def smooth(t):
    a = t.clip(0, 1)
    return a * a * (3 - 2 * a)


def source(p, m, key):
    a = np.asarray(
        Image.open(p / "maps" / f"RJSM_A01_{m}_{key}.png").convert("RGB"), float
    )
    assert a.shape == (1024, 1024, 3)
    return a[(y + 115 * 128) % 1024, (x - 15 * 128 - 64) % 1024]


for key in ["ALBD", "NORM", "COMP"]:
    orig = base / "maps" / f"RJSM_A01_asphalt_{key}.png"
    shutil.copyfile(orig, d / "maps" / orig.name)
    asphalt = source(base, "asphalt", key)
    gravel = source(other, "gravel", key)
    if key == "ALBD":
        noise = (gravel[:, :, 0] - gravel[:, :, 0].mean()) / 255
        t = 0.38 * smooth(1 - (dist + noise * 0.65 + 0.035 * np.sin(wy * 8)) / 0.9)
        t *= smooth((1 - dist) / 0.25)
        gravel *= np.array([0.50, 0.44, 0.42])
    result = asphalt + (gravel - asphalt) * t[:, :, None]
    if key == "NORM":
        v = result - 127.5
        result = np.where(
            t[:, :, None] > 0,
            127.5 + 127.5 * v / np.linalg.norm(v, axis=2, keepdims=True),
            asphalt,
        )
    pixels = np.rint(result).clip(0, 255).astype("uint8")
    assert np.array_equal(pixels[dist >= 1], asphalt[dist >= 1])
    im = Image.fromarray(pixels)
    if key == "ALBD":
        im = im.convert("RGBA")
        sheet = Image.new("RGB", (910, 500), "#192837")
        dr = ImageDraw.Draw(sheet)
        for i, a in enumerate([asphalt, pixels]):
            b = a.copy()
            b[(dist < 0) | (wy < -122.25) | (wy > -115.75)] = [45, 56, 63]
            tile = Image.fromarray(b.astype("uint8")).transpose(
                Image.Transpose.ROTATE_90
            )
            sheet.paste(tile.crop((62, 0, 962, 212)), (5, 34 + 248 * i))
            dr.text(
                (10, 5 + 248 * i),
                [
                    "Native08   /   existing asphalt",
                    "Staff09   /   inner 1 m only     |     outside not simulated",
                ][i],
                font=ImageFont.load_default(size=20),
            )
        sheet.save(out / "compare.png")
    im.save(d / "maps" / f"RJSM_A01_staff09_{key}.png")
rows = []
for edge, shape in enumerate((core, strip)):
    r = row.copy()
    if edge:
        r.update(
            asset="RJSM_A01_StaffEdge_staff09",
            name="StaffEdge_staff09",
            layer="StaffEdge",
            material="staff09",
            texture_repeat_m=2,
            guid=str(uuid.uuid5(uuid.UUID(row["guid"]), "staff09")),
        )

    def vertex(x, y, edge=edge):
        x, y = float(np.float32(x)), float(np.float32(y))
        return [x, y, (x + 15.5) / 2, (y + 123) / 8] if edge else [x, y, x / 8, y / 8]

    tris = [
        [vertex(x, y) for x, y in tri.exterior.coords[:-1]]
        for tri in orient_polygons(constrained_delaunay_triangles(shape)).geoms
    ]
    r.update(triangles=len(tris), vertices=len({tuple(q) for tri in tris for q in tri}))
    rows.append(r)
    (out / (r["name"] + ".json")).write_text(json.dumps(tris))
(d / "projected.json").write_text(json.dumps(rows, indent=2))
