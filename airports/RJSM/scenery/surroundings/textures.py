# /// script
# dependencies = ["numpy", "pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Original corrugated sheet, concrete and painted fascia atlas."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

out = Path(sys.argv[1]) / "textures"
out.mkdir(parents=True)
rng = np.random.default_rng(185)
maps = {
    k: Image.new("RGB", (1024, 1024))
    for k in ("BaseColor", "Roughness", "Metallic", "Normal", "Emissive")
}
palette = [
    (153, 160, 165),
    (182, 191, 196),
    (83, 95, 105),
    (99, 108, 115),
    (131, 139, 147),
    (142, 151, 158),
    (111, 123, 132),
    (76, 83, 88),
    (164, 168, 166),
    (118, 124, 126),
    (192, 195, 193),
    (69, 80, 85),
    (119, 132, 138),
    (124, 132, 133),
    (151, 157, 156),
    (128, 136, 141),
]
y, x = np.indices((256, 256))
for i, c in enumerate(palette):

    def noise(w, h):
        t = Image.fromarray(rng.normal(0, 1, (h, w)).astype("f"))
        return np.array(t.resize((256, 256), Image.Resampling.BICUBIC))

    n = noise(256, 256)
    streak = noise(80, 4)
    cloud = noise(8, 9)
    sheet = i in (0, 1, 4, 5, 6, 8, 12, 14, 15)
    pitch = 8 if i == 1 else 6
    phase = np.cos(x * 2 * np.pi / pitch)
    ridge = np.maximum(0, phase) ** 2 if sheet else n * 0.05
    age = np.maximum(0, noise(24, 3)) * (np.exp(-y / 60) + 0.6 * np.exp((y - 255) / 28))
    val = cloud * 3 + streak * (4 if sheet else 1.5) + n * 2.1 - 9 * age + ridge * 8
    if i in (4, 5, 15):
        val -= 17 * np.exp((y - 255) / 28)
        val -= 12 * (np.mod(y, 48) < 2)
    if i in (0, 4, 5, 15):
        val -= 22
    if i == 1:
        val -= 15
    dy, dx = np.gradient(ridge)
    colors = {
        "BaseColor": np.array(c) + val[..., None],
        "Roughness": 165 + cloud * 7 + n * 3 + age * 11,
        "Metallic": np.full_like(x, 58 if sheet else 5),
        "Normal": np.stack(
            (128 - dx * 42 + n, 128 + dy * 36 + n, 255 - abs(dx) * 5), axis=2
        ),
        "Emissive": np.zeros_like(x),
    }
    for k, a in colors.items():
        maps[k].paste(
            Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGB"),
            ((i % 4) * 256, (i // 4) * 256),
        )
for k, image in maps.items():
    image.save(out / ("T_RJSM_Roofline_Opaque_" + k + ".png"))
