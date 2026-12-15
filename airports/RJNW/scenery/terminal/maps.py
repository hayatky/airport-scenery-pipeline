"""Physical-scale finish library. All textures are generated from numeric profiles."""

import subprocess
from pathlib import Path

from airports.RJNW.scenery._common.atlas import Atlas
from airports.RJNW.scenery._common.workflow import BLENDER

# Albedo (sRGB), roughness, metalness, indirect night light (sRGB).
FINISH = {
    "roof": ("94b6ac", 131, 80, "000000"),
    "cap": ("a5bab6", 87, 164, "000000"),
    "band": ("e1e1e1", 125, 43, "000000"),
    "granite": ("22292b", 92, 12, "362c22"),
    "tile": ("e4e4df", 148, 0, "000000"),
    "oak": ("af9c81", 143, 0, "926137"),
    "floor": ("d7dadc", 70, 0, "846744"),
    "concrete": ("93928a", 192, 0, "000000"),
    "metal": ("96a3a4", 88, 189, "000000"),
    "frame": ("56676a", 97, 152, "000000"),
    "louver": ("424c50", 145, 95, "000000"),
    "plant": ("c4c8be", 146, 54, "000000"),
    "sign": ("00814b", 116, 12, "28734b"),
    "mint": ("73bcb0", 161, 0, "283b34"),
    "lamp": ("fff4df", 85, 0, "eed9b0"),
    "red": ("b43223", 90, 0, "ee3411"),
    "pillar": ("d4cdbd", 139, 23, "98754f"),
    "rail": ("bdc4c6", 71, 217, "000000"),
    "ceiling": ("fafbfc", 184, 0, "b3956a"),
    "shade": ("293c41", 148, 0, "182126"),
    "yellow": ("ebb824", 114, 25, "392609"),
    "green": ("499838", 124, 35, "13250c"),
    "berry": ("e18c9f", 170, 0, "391722"),
    "clock": ("eff0e7", 126, 0, "968369"),
    "blinds": ("76a6aa", 159, 0, "514434"),
    "glass": ("387e88", 26, 0, "000000"),
    "bronze": ("674736", 151, 77, "50301b"),
    "solar": ("23374e", 59, 83, "000000"),
    "shutter": ("b7bcbd", 136, 74, "141616"),
    "orange": ("df692d", 126, 28, "000000"),
    "blue": ("093998", 108, 0, "0a2058"),
    "diffuser": ("fff4df", 91, 0, "fff6e7"),
    "skylight": ("66858b", 81, 63, "393734"),
    "sage": ("8ea99f", 145, 57, "000000"),
    "windows": ("365359", 108, 34, "614c37"),
}


class Sheet(Atlas):
    def project(self, key, us, vs):
        # Keep the same pitch on adjacent panels. Crop small faces instead of
        # shrinking a whole facade onto a reveal.
        density = {
            "roof": 53,
            "cap": 50,
            "band": 53,
            "oak": 76,
            "granite": 75,
            "floor": 48,
            "tile": 95,
            "concrete": 49,
            "ceiling": 40,
            "louver": 115,
            "glass": 65,
            "metal": 92,
            "rail": 96,
            "shutter": 75,
        }.get(key)
        if self.size == 1024 or not density:
            return super().project(key, us, vs)
        x, y, r, b = self.cells[key]
        u, v = min(us), min(vs)
        scale = min(
            density,
            (r - x - 2 * self.pad) / (max(us) - u),
            (b - y - 2 * self.pad) / (max(vs) - v),
        )
        return [
            (
                (x + self.pad + (i - u) * scale) / self.size,
                1 - (b - self.pad - (j - v) * scale) / self.size,
            )
            for i, j in zip(us, vs, strict=True)
        ]


def layouts():
    roof = Sheet(4096).band("roof", 0, 3072).band("cap", 3072, 4096)
    wall = Sheet(4096).band("band", 0, 512).band("floor", 512, 2048)
    for i, key in enumerate(("granite", "oak", "tile", "concrete")):
        x, y = i % 2 * 2048, 2048 + i // 2 * 1024
        wall.cell(key, (x, y, x + 2048, y + 1024))
    trim = Sheet(2048)
    for i, key in enumerate(
        (
            "metal",
            "frame",
            "louver",
            "plant",
            "sign",
            "mint",
            "lamp",
            "red",
            "pillar",
            "rail",
            "ceiling",
            "shade",
            "yellow",
            "green",
            "berry",
            "clock",
        )
    ):
        x, y = i % 4 * 512, i // 4 * 512
        trim.cell(key, (x, y, x + 512, y + (256 if key == "berry" else 512)))
    trim.cell("blinds", (1024, 1792, 1536, 2048), stretch=True)
    for key, extra in (
        ("louver", "shutter"),
        ("yellow", "orange"),
        ("shade", "blue"),
        ("lamp", "diffuser"),
        ("frame", "skylight"),
        ("plant", "solar"),
    ):
        x, y, r, b = trim.cells[key]
        trim.cells[key] = (x, y, r, y + 256)
        trim.cell(extra, (x, y + 256, r, b), stretch=extra == "solar")
    trim.stretch.add("clock")
    roof.cells["cap"] = (0, 3072, 2048, 4096)
    roof.cell("bronze", (2048, 3072, 4096, 4096), stretch=True)
    far = (
        Sheet(1024, 6)
        .band("sage", 0, 320)
        .band("bronze", 320, 416)
        .band("solar", 416, 512)
        .band("band", 512, 768)
        .band("windows", 768, 1024)
    )
    return dict(
        Roof=roof,
        Wall=wall,
        Trim=trim,
        Glass=Sheet(512).band("glass", 0, 512),
        Lod3=far,
    )


def generate(folder, prefix, atlas, *, blender=BLENDER):
    import numpy as np
    from PIL import Image

    scratch = folder.parent / "relief"
    if not scratch.exists() and {"roof", "band"}.intersection(atlas.cells):
        scratch.mkdir()
        subprocess.run(
            [
                blender,
                "-b",
                "--factory-startup",
                "--python-exit-code",
                "1",
                "-P",
                Path(__file__).with_name("bake.py"),
                "--",
                scratch,
            ],
            check=True,
        )

    def color(code):
        return np.array(list(bytes.fromhex(code)), dtype=np.float32)

    def byte(a):
        return np.clip(a, 0, 255).astype("uint8")

    maps = {
        k: Image.new(mode, (atlas.size,) * 2)
        for k, mode in zip(
            ("BaseColor", "Normal", "AO", "Roughness", "Metallic", "Emissive"),
            ("RGBA", "RGB", "L", "L", "L", "RGB"),
            strict=True,
        )
    }
    rng = np.random.default_rng(442)
    for key, (left, top, r, b) in atlas.cells.items():
        w, h = r - left, b - top
        albedo, rough, metal, night = FINISH[key]
        far = atlas.size == 1024

        def noise(k, w=w, h=h):
            a = rng.standard_normal((h // k + 2, w // k + 2), dtype=np.float32)
            return np.asarray(
                Image.fromarray(a).resize((w, h), Image.Resampling.BICUBIC)
            )

        clouds = noise(84)
        micro = noise(2)
        profile = None
        if key in ("roof", "band", "cap") and not far:
            with Image.open(scratch / f"{key}.png") as source:
                profile = np.asarray(source.convert("RGB"))[32].astype("f") / 127.5 - 1
        for start in range(0, h, 256):
            stop = min(start + 256, h)
            y, x = np.mgrid[start:stop, 0:w].astype("f")
            grain = rng.standard_normal(x.shape, dtype=np.float32)
            cloud = clouds[start:stop]
            fine = micro[start:stop]
            tone = 1.8 * cloud + 1.2 * grain + fine
            relief = 0.016 * fine
            joint = np.zeros_like(x)
            alpha = np.full_like(x, 255)
            bounce = np.ones_like(x)

            def seam(axis, pitch, width=1):
                return np.clip(
                    width + 0.5 - np.abs((axis + pitch / 2) % pitch - pitch / 2), 0, 1
                )

            if key == "solar":
                pitch = (w - 2 * atlas.pad) / 18
                joint = np.maximum(
                    seam(x - atlas.pad, pitch, 0.55),
                    seam(y - atlas.pad, (h - 2 * atlas.pad) / 2, 1),
                )
                tone += 127 * joint + 3 * np.cos(x * 0.7)
            elif key == "bronze" and not far:
                joint = seam(x, 43, 1.4)
                tone += 4 * np.cos(x * 0.146)
                bounce = 0.38 + 0.62 * np.exp(
                    -((x / w - 0.5) ** 2 * 22 + ((abs(y / h - 0.5) - 0.21) ** 2) * 45)
                )
            elif key in ("rail", "metal"):
                tone += 3.2 * np.sin(y * 2.8) + 2 * grain
            elif key in ("roof", "cap", "band"):
                pitch = {"roof": 32, "band": 5.3, "cap": 15}[key]
                if far:
                    pitch = 8
                ridge = seam(x - pitch / 2, pitch, pitch * 0.04)
                joint = seam(x, 64 if not far else 24, 0.85) + 0.5 * seam(
                    y, 384 if key == "roof" else 185, 0.8
                )
                tone += (
                    ridge * 6
                    + 2 * np.sin(x * 0.23)
                    + 1.6 * np.sin(np.floor(x / 64) * 37)
                )
                if key == "roof":
                    tone += 3 * cloud - 9 * seam(y, 384, 3)
            elif key in ("granite", "tile", "floor", "ceiling", "concrete", "plant"):
                pitch = {
                    "granite": 65,
                    "tile": 10,
                    "floor": 19,
                    "ceiling": 24,
                    "concrete": 85,
                    "plant": 155,
                }[key]
                joint = np.maximum(seam(x, pitch, 0.74), seam(y, pitch, 0.74))
                tone += np.sin(np.floor(x / pitch) * 21 + np.floor(y / pitch) * 43) * 3
                if key in ("granite", "concrete", "floor"):
                    tone += grain * 6 + 4 * fine - 20 * (grain < -1.85)
                    relief += 0.05 * fine
                if key == "concrete":
                    tone += 6 * cloud - 27 * np.exp(-(h - y) / 18)
                if key in ("floor", "ceiling", "granite"):
                    bounce = (
                        0.72 + 0.23 * np.cos(x / 66) * np.cos(y / 52) + 0.03 * cloud
                    )
                if key == "floor":
                    tone += np.where(
                        (seam(x, 228, 1.5) + seam(y, 228, 1.5)) > 0.5, -53, 0
                    )
            elif key == "oak":
                joint = np.maximum(0.4 * seam(x, 29), seam(y, 130))
                vein = np.sin(0.8 * x + 1.1 * cloud + 0.4 * np.sin(0.06 * y))
                tone += (
                    6 * vein
                    + 3 * np.sin(2.2 * x + 0.4 * cloud)
                    + 4 * np.sin(np.floor(x / 29) * 4)
                )
                relief += 0.08 * vein
            elif key == "shutter":
                joint = seam(y, 7, 0.58)
                relief += 0.42 * (y % 7) / 7
            elif key == "louver":
                joint = seam(y, 13, 2)
                tone += 58 * (y % 13 / 13 - 0.5)
                relief += 1.8 * (y % 13 / 13)
            elif key == "blinds":
                joint = seam(y, 8, 0.6)
                tone += np.cos(y * 0.7854) * 5
                bounce = 0.75 + 0.18 * np.cos(x / 55) + 0.07 * cloud
            elif key == "windows":
                joint = np.maximum(seam(x, 21, 1), seam(y, 128, 3))
                tone += 15 * np.sin((x // 21) * 67) + 16 * y / h
                bounce = (1 - joint) * (0.68 + 0.22 * np.sin(x // 21 * 2))
            elif key == "glass":
                tone = 2 * cloud + 7 * (1 - y / h)
                alpha = 42 + 1.6 * cloud
                relief *= 0.06
            elif key in ("pillar", "lamp", "mint", "shade"):
                bounce = 0.77 + 0.19 * np.cos(x / 44) + 0.04 * cloud
            joint = np.minimum(joint, 1)
            relief -= joint * 0.66
            gy, gx = np.gradient(relief)
            normal = np.stack((-gx, gy, np.ones_like(x)), axis=-1)
            if profile is not None:
                normal += profile[((x % pitch) / pitch * 1024).astype(int) % 1024] - [
                    0,
                    0,
                    1,
                ]
            normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
            rgb = color(albedo) + (tone - 37 * joint)[..., None]
            for channel, a in {
                "BaseColor": np.dstack((rgb, alpha)),
                "Normal": 127.5 + 127.5 * normal,
                "AO": 255 - 57 * joint,
                "Roughness": rough + 2 * cloud + grain + joint * 19,
                "Metallic": metal * (1 - 0.24 * joint),
                "Emissive": color(night) * bounce[..., None],
            }.items():
                maps[channel].paste(Image.fromarray(byte(a)), (left, top + start))
        if key == "clock":
            from math import cos, pi, sin

            from PIL import ImageDraw, ImageFont

            font = ImageFont.load_default(size=57)
            for channel in ("BaseColor", "Emissive"):
                draw = ImageDraw.Draw(maps[channel])
                for number in range(1, 13):
                    theta = number * pi / 6
                    draw.text(
                        (
                            left + w / 2 + 177 * sin(theta),
                            top + h / 2 - 177 * cos(theta),
                        ),
                        str(number),
                        anchor="mm",
                        fill="#142029",
                        font=font,
                    )
    for channel, im in maps.items():
        im.save(folder / f"{prefix}_{channel}.png", compress_level=2)
