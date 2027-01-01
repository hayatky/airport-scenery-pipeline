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
rng = np.random.default_rng(4821)
maps = {
    k: Image.new("RGB", (1024, 1024))
    for k in ("BaseColor", "Roughness", "Metallic", "Normal", "Emissive")
}
palette = [
    (157, 167, 182),
    (196, 198, 199),
    (83, 95, 105),
    (99, 108, 115),
    (162, 163, 166),
    (166, 168, 171),
    (111, 123, 132),
    (76, 83, 88),
    (183, 184, 185),
    (118, 124, 126),
    (192, 195, 193),
    (69, 80, 85),
    (119, 132, 138),
    (124, 132, 133),
    (151, 157, 156),
    (162, 166, 171),
]
palette[1] = (198, 201, 204)
palette[10] = (185, 191, 194)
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
        val -= 14 * (np.mod(x, 60) < 2)
    if i in (0, 4, 5, 15):
        val -= 22
    if i in (1, 12):
        val -= 7
    if i == 11:
        val += 32 * np.exp(-y / 110) + 7 * noise(5, 1)
        val += 64 * ((abs(y - 128) < 5) | (abs(x - 128) < 4))
    if i in (1, 12):
        val -= 9 * (np.mod(y, 64) < 2)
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
    if i == 7:
        shade = 42 * np.exp(-(((y - 63) / 57) ** 2)) - 21 * np.exp(
            -(((y - 232) / 48) ** 2)
        )
        shade += 4 * noise(10, 3) - 18 * (abs(x - 128) < 4)
        colors["BaseColor"] = np.array([53, 68, 78]) + (val + shade)[..., None]
        colors["Roughness"] = 78 + cloud * 4
    if i == 8:
        shade = -np.exp(-y / 28) * 24 - np.exp((y - 255) / 22) * 19 + streak * 3
        shade -= np.where(np.abs((x + 36) % 61 - 30) < 1, 8, 0)
        colors["BaseColor"] = (
            np.array([180, 178, 171]) + (val * 0.67 + shade)[..., None]
        )
    if i == 13 and "--warm" in sys.argv:
        patches = np.clip(0.45 + 0.35 * cloud + 0.18 * streak, 0, 1)
        colors["BaseColor"] = (
            np.array([174, 174, 168])
            + val[..., None]
            + patches[..., None] * np.array([-8, -48, -58])
        )
        colors["Roughness"] += patches * 28
    for k, a in colors.items():
        maps[k].paste(
            Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGB"),
            ((i % 4) * 256, (i // 4) * 256),
        )
for k, image in maps.items():
    image.save(out / ("T_" + Path(sys.argv[1]).name + "_Opaque_" + k + ".png"))
