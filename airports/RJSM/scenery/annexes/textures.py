# /// script
# dependencies = ["numpy", "pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Author local, repeatable PBR atlases. No photographs in the texture inputs."""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
root = Path(sys.argv[1])
root.mkdir(exist_ok=False, parents=True)
rng = np.random.default_rng(405)
tile = 512
palette = [
    (208, 204, 183),
    (235, 228, 204),
    (82, 122, 155),
    (65, 71, 73),
    (158, 158, 148),
    (123, 130, 129),
    (44, 55, 63),
    (84, 97, 98),
    (245, 229, 184),
    (97, 75, 48),
    (191, 189, 178),
    (167, 115, 47),
    (162, 170, 168),
    (148, 149, 142),
    (104, 107, 103),
    (220, 216, 201),
]
maps = {
    s: Image.new(
        "RGB" if s in ("BaseColor", "Normal", "Emissive") else "L", (2048, 2048)
    )
    for s in ("BaseColor", "Roughness", "Metallic", "Normal", "Emissive")
}


def noise(n, m):
    return np.asarray(
        Image.fromarray(rng.normal(size=(m, n)).astype("f")).resize(
            (tile, tile), Image.Resampling.BICUBIC
        )
    )


v, u = np.indices((tile, tile)) / tile
for i, base in enumerate(palette):
    grain = noise(tile, tile)
    macro = noise(8, 8)
    streaks = noise(95, 4)
    height = grain * 0.025
    value = grain * 3 + macro * 3 + streaks * 2
    rough = 172
    metal = 0
    if i in (0, 1, 10, 15):
        value -= np.exp(-v * 11) * (16 + streaks * 5) + np.exp(-(1 - v) * 10) * (
            24 + macro * 7
        )
        joint = abs(((u + 0.125) % 0.25) - 0.125) < 0.002
        value -= joint * 15
        height -= joint * 0.11
    if i in (2, 5, 12, 14):
        t = v if i == 12 else u
        rib = t * ([34, 14][i == 2]) % 1
        profile = np.clip((0.12 - abs(rib - 0.5)) * 22, 0, 1)
        height += profile * 0.52
        value += profile * 14 - 10 * np.exp(-abs(rib - 0.34) * 26)
        metal = 44
        rough = 128
    if i == 13:
        value += noise(58, 64) * 6 + grain * 4
        height += macro * 0.2
    if i in (3, 6, 7, 8, 9):
        rough = 82
        metal = 55 if i == 3 else 0
    rgb = np.clip(np.array(base) + value[..., None], 0, 255)
    dx = np.roll(height, 1, 1) - np.roll(height, -1, 1)
    dy = np.roll(height, -1, 0) - np.roll(height, 1, 0)
    normal = np.stack((dx, dy, np.ones_like(dx)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    at = (i % 4 * tile, i // 4 * tile)
    for key, data in (
        ("BaseColor", rgb),
        ("Normal", (normal + 1) * 127.5),
        ("Roughness", np.clip(rough + value * 0.45, 0, 255)),
    ):
        maps[key].paste(Image.fromarray(data.astype("uint8")), at)
    maps["Metallic"].paste(Image.new("L", (tile, tile), metal), at)
    if i == 12:
        spill = np.exp(-v * 3.3 - ((u - 0.5) * 2.4) ** 2)
        maps["Emissive"].paste(
            Image.fromarray(
                (spill[..., None] * np.array([66, 56, 38])).astype("uint8")
            ),
            at,
        )
    if i in (8, 9, 11):
        maps["Emissive"].paste(
            Image.new(
                "RGB",
                (tile, tile),
                {8: (255, 240, 201), 9: (151, 133, 97), 11: (70, 49, 21)}[i],
            ),
            at,
        )
master = root / "atlas"
master.mkdir()
for role, im in maps.items():
    im.save(master / f"Opaque_{role}.png", compress_level=1)
glass = {
    "BaseColor": (171, 199, 203, 71),
    "Normal": (128, 128, 255),
    "Metallic": 0,
    "Roughness": 58,
    "Emissive": (0, 0, 0),
}
for role, val in glass.items():
    Image.new(
        "L" if isinstance(val, int) else "RGBA" if len(val) == 4 else "RGB",
        (256, 256),
        val,
    ).save(master / f"Glass_{role}.png")
for name in json.loads((HERE / "dimensions.json").read_text()):
    folder = root / name / "textures"
    folder.mkdir(parents=True)
    for path in master.glob("*.png"):
        shutil.copyfile(path, folder / f"T_RJSM_{name}_{path.name}")
