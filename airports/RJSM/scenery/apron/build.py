# /// script
# dependencies = ["numpy>=2","pillow>=12","scipy"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate optional transparent apron details. No imagery or simulator data inputs."""

import json
import math
import sys
import uuid
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

here = Path(__file__).resolve().parent
home = here.parents[1]
root = Path(sys.argv[1]).resolve()
tex = root / "textures"
tex.mkdir(parents=True, exist_ok=False)
layout = json.loads((home / "layout.json").read_text())
datum = layout["terminal"]
stands = layout["ground"]["apron"]["stands_local_x_m"]
angle = math.radians(datum["heading_deg"])


def geo(x, y):
    c, s = math.cos(angle), math.sin(angle)
    return (
        round(datum["lon"] + (x * c + y * s) / 84512, 10),
        round(datum["lat"] + (y * c - x * s) / 111048, 10),
    )


def raster(name, x0, y0, w, h, seed):
    rng = np.random.default_rng(seed)
    width = 1024
    height = 512 if h / w < 0.5 else 1024
    y, x = np.indices((height, width), dtype="f")
    x = (x + 0.5) * w / width + x0
    y = y0 + h - (y + 0.5) * h / height

    def grain(n, m=None):
        return np.asarray(
            Image.fromarray(rng.normal(0, 1, (m or n, n)).astype("f")).resize(
                (width, height), Image.Resampling.BICUBIC
            )
        )

    fine = grain(width, height)
    medium = grain(225)
    cloud = grain(17)
    edge = grain(53)
    ragged = 0.032 * medium + 0.055 * edge + 0.018 * fine
    ink = Image.new("L", (width, height))
    draw = ImageDraw.Draw(ink)

    def line(points, thick, strength):
        draw.line(
            [((a - x0) * width / w, (y0 + h - b) * height / h) for a, b in points],
            strength,
            max(1, round(thick * width / w)),
            joint="curve",
        )

    def patch(cx, cy, rx, ry):
        d = np.maximum(abs(x - cx) - rx, abs(y - cy) - ry) + ragged
        return np.clip(0.5 - d * 11, 0, 1)

    tint = np.zeros_like(x)
    alpha = np.zeros_like(x)
    if name.startswith("Wear"):
        u = x - x0 - w / 2
        for sign in [-1, 1]:
            for _ in range(5):
                dx = rng.uniform(3.5, 10) * sign
                length = rng.uniform(2, 6)
                cy = rng.uniform(62, 88)
                alpha += np.exp(
                    -(
                        ((u - dx + cloud * 0.11) / rng.uniform(0.45, 2.4)) ** 2
                        + ((y - cy) / length) ** 2
                    )
                ) * rng.uniform(9, 27)
            for _ in range(int(rng.integers(2, 5))):
                a = rng.uniform(4.2, 8.5) * sign
                centre = x0 + w / 2 + a
                cy = rng.uniform(61, 78)
                curve = rng.uniform(-0.0018, 0.0038)
                drift = rng.uniform(-0.025, 0.03)
                extent = int(rng.integers(7, 19))
                for offset in [0, rng.uniform(0.37, 0.61)]:
                    line(
                        [
                            (
                                centre + offset + curve * i * i * sign + drift * i,
                                cy + i * 0.35,
                            )
                            for i in range(-extent, extent)
                        ],
                        rng.uniform(0.12, 0.23),
                        int(rng.integers(17, 40)),
                    )
            for _ in range(32):
                dx = rng.uniform(3, 11) * sign
                cy = rng.uniform(58, 85)
                rx = rng.uniform(0.05, 0.48)
                ry = rx * rng.uniform(0.55, 1.6)
                alpha += np.exp(
                    -(
                        ((u - dx + ragged * 0.43) / rx) ** 2
                        + ((y - cy + ragged * 0.29) / ry) ** 2
                    )
                ) * rng.uniform(17, 78)
        alpha += gaussian_filter(np.asarray(ink, dtype="f"), 1.05)
        alpha *= np.clip((abs(u) - 2.7) / 1.5, 0, 1)
        if name == "Wear2":
            # Leave a broad clearance around the common bridge and its presumed sweep.
            alpha *= np.clip((np.hypot(x - 22, y - 45) - 27) / 4, 0, 1)
            alpha *= np.clip((abs(u) - 5.5) / 2.1, 0, 1)
        alpha *= np.clip(0.87 + 0.26 * medium + 0.19 * cloud + 0.23 * fine, 0, 1)
        limit = 72
    elif name == "West":
        # Aged west panels have a warmer cast. Do not impose a second joint grid.
        tint[:] = 0.44
        alpha = 24 + 4 * cloud + 2 * edge + grain(9, 9) * 5 + 2 * fine
        alpha *= np.clip((abs(x - stands["3"]) - 3) / 3.5, 0, 1)
        # Fade into the surrounding concrete instead of a rectangular raised edge.
        alpha *= np.clip((y0 + h - y + cloud * 0.96) / 15, 0, 1) * np.clip(
            (x - x0 + edge * 0.8) / 6, 0, 1
        )
        for a, b, rx, ry in [
            (-81, 95, 3.41, 3.54),
            (-39, 66, 3.63, 3.54),
            (-68, 58, 2.88, 1.23),
            (-35, 104, 3.59, 3.6),
        ]:
            seal = patch(a, b, rx, ry)
            alpha += seal * 25
            tint += seal * (0.46 if a < -70 else -0.25)
        limit = 58
    elif name == "Seals":
        # Short isolated cold repairs. These are not a pavement tiling pattern.
        for a, b, rx, ry in [
            (-15, 50, 1.91, 0.29),
            (-7.3, 51.1, 1.17, 0.49),
            (-5.5, 43.2, 1.46, 0.54),
            (-19, 47.2, 1.42, 0.63),
            (-24, 51.6, 1.58, 0.41),
        ]:
            mask = patch(a, b, rx, ry)
            alpha += mask * (57 + 8 * cloud + fine * 8)
            tint += mask * (0.52 if a < -16 else 0.1)
            for cy in [b - ry, b + ry]:
                line(
                    [
                        (a - rx + j * 0.1, cy + rng.normal(0, 0.038))
                        for j in range(int(rx * 20))
                    ],
                    0.066,
                    86,
                )
        for a, b in [(-21, 47), (-7, 51), (-15, 50)]:
            path = [(a, b)]
            for _i in range(36):
                p, q = path[-1]
                path.append((p + rng.normal(0, 0.064), q + rng.uniform(0.048, 0.11)))
            line(path, 0.036, 85)
            line([(q - 0.03, p + 0.03) for q, p in path[5:15]], 0.08, 45)
        alpha += gaussian_filter(np.asarray(ink, dtype="f"), 0.52)
        limit = 94
    elif name == "Service":
        for j in range(3):
            ymid = 37.9 + j * 1.68
            alpha += np.exp(-(((y - ymid + cloud * 0.07) / 0.46) ** 2)) * (
                10 + 4 * edge + 4 * cloud
            )
        for cx, cy in [(-67, 36), (-58, 42), (-48, 38), (-43, 42)]:
            alpha += patch(cx, cy, rng.uniform(1.1, 2.1), rng.uniform(0.45, 1.1)) * (
                42 + 9 * medium
            )
        for _n in range(8):
            a = rng.uniform(-72, -41)
            b = rng.uniform(36, 43)
            line([(a + j * 0.33, b + 0.013 * j * j) for j in range(-8, 10)], 0.085, 26)
        alpha += gaussian_filter(np.asarray(ink, dtype="f"), 0.7)
        limit = 69
    else:
        raise ValueError(name)
    fade = np.minimum.reduce([x - x0, x0 + w - x, y - y0, y0 + h - y])
    alpha = np.clip(alpha, 0, limit) * np.clip(
        (fade - 0.22) / (0.55 if name == "Seals" else 1.9), 0, 1
    )
    value = 47 + 113 * tint + fine * 9 + cloud * 4 + medium * 4
    rgba = np.stack((value + 5, value + 1, value - 4, alpha), axis=-1)

    def save(role, a):
        Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(
            tex / f"{name}_{role}.png"
        )

    save("BaseColor", rgba)
    save("Roughness", 202 + fine * 8 + 10 * cloud - alpha * 0.32)
    dy, dx = np.gradient(gaussian_filter(alpha, 0.65))
    save(
        "Normal",
        np.stack(
            [
                128 + dx * 0.47 + fine * 1.25,
                128 - dy * 0.47 + medium * 1.25,
                255 - abs(dx) * 0.031,
            ],
            axis=-1,
        ),
    )
    return dict(
        size=[width, height],
        max_alpha=int(alpha.max()),
        coverage_m2=round(float((alpha >= 2).mean()) * w * h, 2),
        equivalent_opaque_m2=round(float(alpha.mean()) * w * h / 255, 2),
    )


rows = []
features = []
for i, (name, x, y, w, h) in enumerate(
    [
        ("West", -90, 52, 64, 64),
        ("Service", -75, 34, 42, 12),
        ("Seals", -28, 42, 26, 14),
        *[(f"Wear{k}", x - 15, 55, 30, 39) for k, x in stands.items()],
    ]
):
    metrics = raster(name, x, y, w, h, 707 + i)
    corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    ll = [geo(a, b) for a, b in corners]
    row = dict(
        name=name,
        layer=name,
        asset="RJSM_AP01_" + name,
        guid=str(uuid.uuid5(uuid.NAMESPACE_URL, "RJSM/apron/" + name)),
        priority=i + 1,
        enabled=False,
        lat=datum["lat"],
        lon=datum["lon"],
        heading=datum["heading_deg"],
        material=name,
        min_size=[0],
        xy=corners,
        lonlat=ll,
        triangles=2,
        **metrics,
    )
    rows.append(row)
    features.append(
        dict(
            type="Feature",
            properties=dict(layer=name, enabled=False),
            geometry=dict(type="Polygon", coordinates=[[*ll, ll[0]]]),
        )
    )
(root / "layers.json").write_text(json.dumps(rows, indent=2))
(root / "bounds.geojson").write_text(
    json.dumps(dict(type="FeatureCollection", features=features))
)
