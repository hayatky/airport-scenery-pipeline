# /// script
# dependencies = ["numpy", "pillow", "pyproj"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Painted standing seams, render, flashings and opaque window bays."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from pyproj import Geod

here = Path(__file__).resolve().parent
variant = sys.argv[2] if len(sys.argv) > 2 else "Row"
data = json.loads((here / (variant.lower() + ".json")).read_text())[0]
asset = data["id"]
out = Path(sys.argv[1]) / asset
folder = out / "textures"
folder.mkdir(parents=True)
origin = json.loads((here.parents[1] / "layout.json").read_text())["origin"]
x, y, _ = data["origin_enu_m"]
lon, lat, _ = Geod(ellps="WGS84").fwd(
    origin["lon"], origin["lat"], np.degrees(np.arctan2(x, y)), np.hypot(x, y)
)
prefix = f"T_{asset}_Opaque"
manifest = dict(
    asset=asset,
    guid="497ed489-5e08-4ece-b6c6-c8f923cfc88d"
    if variant == "Court"
    else "c386061b-882b-474c-aefc-ccb14b777e6b",
    package="rjsm-misawa",
    creator="RJSM",
    profile="building",
    has_glass=False,
    min_size=[30, 14, 4, 0],
    materials={"Opaque": prefix},
    lod_materials=[["Opaque"] for _ in range(4)],
    placement=dict(
        lat=round(lat, 8),
        lon=round(lon, 8),
        heading=data["heading_deg"],
        approximate=True,
    ),
    verified_in_sim=False,
)
(out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
rng = np.random.default_rng(5105)
size = 1024
base = np.empty((size, size, 3))
metal = np.zeros((size, size))
rough = np.zeros_like(metal)
height = np.zeros_like(metal)


def noise(w, h):
    return np.asarray(
        Image.fromarray(rng.standard_normal((h, w), dtype="f")).resize(
            (size, size), Image.Resampling.BICUBIC
        )
    )


v, u = np.indices((size, size))
fine = noise(size, size)
field = noise(24, 32)
streak = noise(240, 7)
for i, color in enumerate(
    [
        (68, 72, 79),
        (89, 94, 98),
        (194, 187, 170),
        (161, 154, 140),
        (102, 101, 96),
        (65, 71, 75),
        (202, 196, 181),
        (181, 177, 165),
        (68, 72, 79),
        (115, 119, 124),
    ]
):
    if variant == "Court" and i == 8:
        color = (211, 210, 204)
    if variant == "Court" and i == 9:
        color = (140, 129, 109)
    y = i // 2 * 128 if i < 8 else 512
    h = 128 if i < 8 else 512
    x = i % 2 * 512
    sl = np.s_[y : y + h, x : x + 512]
    X = (u[sl] - x - 8).clip(0, 495) / 496
    Y = (v[sl] - y - 8).clip(0, h - 17) / (h - 16)
    grain = fine[sl]
    cloud = field[sl]
    runoff = streak[sl]
    val = grain * 2 + cloud * 2.5 + runoff * 1.2
    rough[sl] = 193 + grain * 6 + cloud * 8
    height[sl] = grain * 0.05
    if i < 2:
        seam = (X * 24) % 1
        val += (
            np.where(seam < 0.07, -14, np.where(seam < 0.14, 10, 0))
            + rng.normal(0, 2, 24)[(X * 24).astype(int)]
        )
        height[sl] += (seam < 0.1) * 0.65
        rough[sl] -= 42
        metal[sl] = 22
    elif i in [2, 3, 4, 5]:
        val -= Y**5 * (14 + 4 * runoff)
        val -= np.exp(-Y * 18) * (17 + 4 * runoff)
    elif i in [6, 7]:
        # Five paired, shaded bays on each of three levels.
        phase = X * 5 % 1
        levels = 2 if variant == "Court" and i == 7 else 3
        floor = Y * levels % 1
        val -= np.exp(-floor * 18) * (12 + runoff * 3) + Y**6 * 9
        val -= np.exp(-Y * 25) * 32
        opening = (phase > 0.17) & (phase < 0.83) & (floor > 0.225) & (floor < 0.73)
        pane = (
            (phase > 0.199)
            & (phase < 0.801)
            & (abs(phase - 0.5) > 0.015)
            & (floor > 0.26)
            & (floor < 0.695)
            & (abs(floor - 0.42) > 0.014)
        )
        val[opening] -= 102
        height[sl][opening] -= 0.65
        rough[sl][pane] = 68
        val[(floor > 0.73) & (floor < 0.77) & (abs(phase - 0.5) < 0.36)] += 15
    else:
        if i == 8:
            rough[sl] -= 42
            metal[sl] = 22
            val *= 0.35
        else:
            val -= ((X * 14 % 1) < 0.045) * 8 + ((Y * 12 % 1) < 0.03) * 6
    base[sl] = color + val[:, :, None]
    if i in [6, 7]:
        light = rng.uniform(-8, 11, (3, 5))[
            (Y * levels).astype(int), (X * 5).astype(int)
        ]
        glass = (
            np.array([52, 70, 81])
            + (light + 24 * (0.6 - floor) + grain + cloud * 2)[:, :, None]
        )
        base[sl][pane] = glass[pane]
dy, dx = np.gradient(height)
norm = np.stack([-dx, dy, np.ones_like(dx)], axis=-1)
norm /= np.linalg.norm(norm, axis=-1, keepdims=True)
for key, pixels in [
    ("BaseColor", base),
    ("Normal", (norm + 1) * 127.5),
    ("Metallic", metal),
    ("Roughness", rough),
    ("Emissive", np.zeros_like(base)),
]:
    Image.fromarray(np.clip(np.rint(pixels), 0, 255).astype("uint8")).save(
        folder / f"{prefix}_{key}.png"
    )
