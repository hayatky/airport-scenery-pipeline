# SPDX-License-Identifier: GPL-3.0-or-later
"""Seamless image materials in metres. All source noise is generated locally."""

import numpy as np
from PIL import Image

# RGB, width (m), roughness, approximate grain
PALETTE = {
    "slabs": ((176, 169, 158), 20, 0.78, 8),
    "asphalt": ((78, 78, 77), 8, 0.86, 13),
    "walk": ((152, 148, 140), 4, 0.8, 9),
    "grass": ((99, 109, 57), 6, 0.9, 18),
    "yellow": ((229, 164, 35), 2, 0.67, 11),
    "red": ((165, 37, 30), 2, 0.69, 10),
    "white": ((211, 210, 196), 2, 0.74, 12),
    "black": ((47, 44, 42), 2, 0.84, 6),
    "blue": ((39, 100, 143), 2, 0.74, 9),
    "tactile": ((216, 158, 54), 0.30, 0.76, 7),
    "guide": ((216, 158, 54), 0.30, 0.76, 7),
    "gutter": ((121, 116, 109), 0.8, 0.8, 10),
    "patch": ((91, 84, 80), 3, 0.84, 11),
    "curb": ((156, 151, 138), 1, 0.82, 9),
}


def bake(root):
    root.mkdir()
    rng = np.random.default_rng(411)
    for name, (rgb, tile, rough, grain) in PALETTE.items():
        size = (
            2048
            if name == "slabs"
            else 1024
            if name in ("asphalt", "walk", "grass")
            else 256
        )

        def noise(n, side=size):
            data = rng.standard_normal((n, n), dtype=np.float32)
            return np.asarray(
                Image.fromarray(np.pad(data, 2, mode="wrap")).resize(
                    (side, side), Image.Resampling.BICUBIC, box=(2, 2, n + 2, n + 2)
                )
            )

        fine = noise(size)
        medium = noise(size // 6)
        cloud = noise(9) * 0.58
        value = grain * (fine + 0.53 * medium + 0.48 * cloud + 0.28 * noise(38))
        bump = 0.045 * fine + 0.04 * medium
        y, x = np.indices((size, size), dtype=np.float32) * tile / size
        if name in ("slabs", "walk", "curb"):
            pitch = {"slabs": 5, "walk": 1, "curb": 1}[name]
            distance = abs((x + pitch / 2) % pitch - pitch / 2)
            if name != "curb":
                distance = np.minimum(
                    distance, abs((y + pitch / 2) % pitch - pitch / 2)
                )
            width = 0.014 if name == "slabs" else 0.006
            seam = np.clip(1.6 - distance / width + fine * 0.12, 0, 1)
            value -= seam * 100 + np.exp(-distance / (width * 7)) * 16
            bump -= seam * 0.38
            patch = rng.uniform(-9, 10, (4, 4))
            value += patch[(y // pitch).astype(int) % 4, (x // pitch).astype(int) % 4]
            value += rng.normal(0, 1.8, (size, 1))
            if name == "slabs":
                value -= np.maximum(0, noise(15) - 0.7) ** 2 * 4
                value -= 12 * np.exp(-distance / 0.08) * (0.6 + cloud)
        elif name == "guide":
            raised = np.clip((0.016 - abs(x % 0.075 - 0.0375)) * 420, 0, 1) * np.clip(
                (0.142 - abs(y - 0.15)) * 400, 0, 1
            )
            bump += raised * 0.6
            value += raised * 28
        elif name in ("asphalt", "patch"):
            value -= np.maximum(noise(20) - 0.85, 0) ** 2 * 8
            value -= 8 * np.exp(-(((y - 2.1) / 0.27) ** 2)) + 6 * np.exp(
                -(((y - 3.8) / 0.25) ** 2)
            )
            value += noise(64) * 2.2
        elif name == "gutter":
            distance = abs((x + 0.4) % 0.8 - 0.4)
            value -= 60 * np.exp(-distance / 0.009) + 16 * abs(y - 0.4)
            bump -= 0.34 * np.exp(-distance / 0.008)
        elif name == "tactile":
            raised = np.clip(
                (0.014 - np.hypot(x % 0.06 - 0.03, y % 0.06 - 0.03)) * 420, 0, 1
            )
            bump += raised * 0.51
            value += raised * 24
        elif name in ("white", "red", "black", "yellow", "blue"):
            value -= (
                np.clip(medium * 0.55 + fine * 0.5 + cloud * 0.35 - 1.15, 0, 1) * 125
            )
        elif name == "grass":
            value += medium * 13 + cloud * 6

        def save(role, a, key=name):
            Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(
                root / f"{key}_{role}.png"
            )

        save("BaseColor", np.array(rgb, dtype=np.float32) + value[:, :, None])
        save("Roughness", rough * 255 + value * 0.24)
        dx = np.roll(bump, 1, 1) - np.roll(bump, -1, 1)
        dy = np.roll(bump, -1, 0) - np.roll(bump, 1, 0)
        normal = np.stack((dx, dy, np.ones_like(dx)), axis=-1)
        normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
        save("Normal", 127.5 * (normal + 1))


def street_atlas(root):
    from PIL import ImageDraw, ImageFont
    from rjsm_inputs import font_path

    rng = np.random.default_rng(2701)
    colors = [
        (59, 80, 28),
        (94, 115, 46),
        (100, 82, 66),
        (160, 166, 165),
        (40, 49, 55),
        (247, 242, 202),
        (174, 182, 182),
        (48, 62, 31),
    ]
    texture = Image.new("RGB", (1024, 1024))
    emission = Image.new("RGB", texture.size)
    for i, col in enumerate(colors):
        origin = (i % 4 * 256, i // 4 * 256)
        noise = rng.normal(0, 6, (256, 256))
        if i in (0, 1, 7):
            for size, gain in ((12, 13), (58, 21), (114, 11)):
                noise += np.asarray(
                    Image.fromarray(
                        rng.normal(0, gain, (size, size)).astype("f")
                    ).resize((256, 256))
                )
        texture.paste(
            Image.fromarray(np.clip(noise[..., None] + col, 0, 255).astype("uint8")),
            origin,
        )
    ImageDraw.Draw(emission).rectangle((256, 256, 511, 511), fill=(255, 235, 198))
    draw = ImageDraw.Draw(texture)
    draw.rectangle((0, 512, 1023, 1023), fill=(162, 199, 211))
    fontfile = font_path()

    def caption(x, y, text, size, color):
        font = ImageFont.truetype(str(fontfile), size)
        draw.text((x, y), text, fill=color, font=font, anchor="mm", stroke_width=1)

    draw.rounded_rectangle((10, 530, 111, 630), radius=29, fill="#16488a")
    caption(60, 570, "P", 86, "white")
    for i, ch in enumerate("三沢空港第一駐車場"):
        caption(61, 654 + i * 33, ch, 31, "#122534")
    caption(61, 960, "無料", 30, "#a61a1a")
    caption(61, 990, "FREE", 20, "#a61a1a")
    draw.rectangle((160, 530, 554, 954), fill="#13438c")
    caption(355, 687, "P", 222, "white")
    caption(355, 840, "入口 →", 76, "white")
    caption(355, 916, "ENTRANCE", 39, "white")
    texture.save(root / "Street_BaseColor.png")
    emission.save(root / "Street_Emission.png")
    Image.new("L", texture.size, 185).save(root / "Street_Roughness.png")
    Image.new("RGB", texture.size, (128, 128, 255)).save(root / "Street_Normal.png")
