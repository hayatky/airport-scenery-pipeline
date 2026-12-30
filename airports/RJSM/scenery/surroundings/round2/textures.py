# /// script
# dependencies = ["numpy", "pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Painted folded steel, zinc trim and precast base. No external source images."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

prefix = json.loads(Path(__file__).with_name("manifest.json").read_text())["materials"][
    "Opaque"
]
out = Path(sys.argv[-1]) / "textures"
out.mkdir(parents=True)
rng = np.random.default_rng(317)
size = 512
y, x = np.indices((size, size), dtype="f")
atlas = {
    key: Image.new("RGB", (2048, 2048))
    for key in ("BaseColor", "Normal", "Metallic", "Roughness", "Emissive")
}


def noise(w, h):
    a = Image.fromarray(rng.standard_normal((h, w)).astype("f"))
    return np.asarray(a.resize((size, size), Image.Resampling.BICUBIC))


# SR02 swatches, left to right from top. The first two rows are the broad surfaces.
for i, tint in enumerate(
    [
        (165, 178, 185),
        (166, 177, 183),
        (170, 181, 187),
        (164, 174, 179),
        (118, 134, 141),
        (124, 140, 145),
        (121, 136, 144),
        (130, 143, 146),
        (104, 110, 109),
        (51, 65, 74),
        (91, 106, 114),
        (153, 165, 166),
        (66, 77, 84),
        (81, 94, 101),
        (92, 100, 103),
        (58, 68, 72),
    ]
):
    grain = noise(size, size)
    haze = noise(10, 12)
    runoff = np.maximum(noise(120, 4), 0) * np.exp(-y / 95)
    pigment = 2.3 * grain + 3.4 * haze + 1.9 * noise(54, 40) - 11 * runoff
    height = grain * 0.009
    roughness = 164 + grain * 4 + haze * 5 + runoff * 13
    metal = 14
    if i < 8:
        # 480 px useful width, eight roof pans or twenty-four narrow wall flutes.
        pitch = 60 if i < 4 else 20
        dist = np.abs((x - 16 + pitch / 2) % pitch - pitch / 2)
        fold = np.clip((4.6 - dist) / 2.6, 0, 1)
        height = height + fold * (0.9 if i < 4 else 1.2)
        pigment += (
            fold * 5 - 7 * np.exp(-(((dist - 5) / 1.6) ** 2)) + noise(98, 3) * 2.5
        )
        pigment -= np.exp((y - 512) / 44) * (9 if i < 4 else 27)
        metal = 36
    elif i == 8:
        pores = np.maximum(0, -noise(340, 340) - 1.45)
        height += 0.09 * haze - 0.26 * pores
        pigment += grain * 5 - 29 * pores - 23 * np.exp((y - 512) / 100)
        roughness += 48
        metal = 0
    elif i == 9:
        pigment = 7 * haze + 15 * (1 - y / size) + 0.9 * grain
        roughness = 75 + 3 * haze
    elif i == 11:
        metal = 128
        roughness -= 38
    dy, dx = np.gradient(height)
    normals = np.stack((-dx, dy, np.ones_like(dx)), axis=-1)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    for key, pixels in {
        "BaseColor": np.array(tint) + pigment[..., None],
        "Normal": (normals + 1) * 127.5,
        "Roughness": roughness,
        "Metallic": np.full_like(x, metal),
    }.items():
        tile = Image.fromarray(pixels.round().clip(0, 255).astype("uint8")).convert(
            "RGB"
        )
        atlas[key].paste(tile, (size * (i % 4), size * (i // 4)))
for key, im in atlas.items():
    im.save(out / f"{prefix}_{key}.png")
