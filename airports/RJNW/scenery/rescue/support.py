"""Architectural trims and repeated fittings for the three apron buildings."""

from airports.RJNW.scenery._common import pbr
from airports.RJNW.scenery._common.atlas import Atlas


class BuildingAtlas(Atlas):
    """Keep primary surfaces at 40 px/m, even when split by glazing."""

    def project(self, key, us, vs):
        if key not in {"roof", "wall", "floor", "plinth"}:
            return super().project(key, us, vs)
        x, y, r, b = self.cells[key]
        u, v = min(us), min(vs)
        scale = min(
            40,
            (r - x - 2 * self.pad) / (max(us) - u),
            (b - y - 2 * self.pad) / (max(vs) - v),
        )
        return [
            (
                (x + self.pad + (a - u) * scale) / self.size,
                1 - (b - self.pad - (c - v) * scale) / self.size,
            )
            for a, c in zip(us, vs, strict=True)
        ]


def layouts(glazed=True):
    a = BuildingAtlas(2048, 10)
    a.cell("roof", (0, 0, 1200, 1200))
    a.cell("wall", (0, 1200, 1200, 1560))
    a.cell("floor", (0, 1560, 1200, 1980))
    a.cell("plinth", (0, 1980, 1200, 2048))
    a.cell("shutter", (1200, 0, 2048, 560), stretch=True)
    a.cell("concrete", (1200, 560, 2048, 920))
    a.cell("louver", (1200, 920, 2048, 1136))
    for i, key in enumerate(
        (
            "metal",
            "band",
            "paint",
            "dark",
            "letters",
            "yellow",
            "lamp",
            "window",
            "glow",
            "blue",
        )
    ):
        x, y = 1200 + i % 2 * 424, 1136 + i // 2 * 180
        a.cell(key, (x, y, x + 424, y + 180), stretch=key in {"window", "glow", "blue"})
    result = {"Opaque": a}
    if glazed:
        result["Glass"] = Atlas(512, 12).cell("glass", (0, 0, 512, 512))
    return result


def generate(folder, prefix, atlas):
    import numpy as np
    from PIL import Image

    finishes = {
        "shutter": "louver",
        "plinth": "concrete",
        "blue": "paint",
        "dark": "paint",
        "letters": "paint",
        "yellow": "paint",
        "window": "paint",
        "glow": "paint",
        "floor": "concrete",
        "glass": "paint",
    }
    if "Power" in prefix:
        finishes["roof"] = "concrete"
    else:
        finishes["wall"] = "paint"
    pbr.generate(folder, prefix, atlas, finishes=finishes)
    colors = {
        "wall": (218, 221, 219),
        "band": (172, 183, 185),
        "paint": (232, 234, 230),
        "dark": (42, 55, 61),
        "letters": (23, 78, 69) if "Cargo" in prefix else (54, 65, 68),
        "yellow": (239, 172, 42),
        "window": (66, 91, 101),
        "glow": (143, 150, 144),
        "floor": (103, 111, 113),
        "glass": (143, 181, 190),
        "roof": (132, 159, 149)
        if "Cargo" in prefix
        else (167, 164, 158)
        if "Power" in prefix
        else (205, 211, 211),
        "blue": (72, 99, 112),
    }
    for role in ("BaseColor", "Emissive", "Normal", "Roughness", "Metallic", "AO"):
        path = folder / f"{prefix}_{role}.png"
        with Image.open(path) as src:
            im = src.copy()
        for key, rect in atlas.cells.items():
            data = np.array(im.crop(rect), dtype=float)
            h, w = data.shape[:2]
            y, x = np.mgrid[:h, :w]
            if role == "BaseColor" and key in colors:
                data[:, :, :3] += (
                    np.array(colors[key]) - pbr.FINISHES[finishes.get(key, key)][0]
                )
                if key == "glass":
                    data[:, :, 3] = 86
            elif role == "Roughness" and key in {"glass", "window"}:
                data[:] = 20 if key == "glass" else 55
            elif key == "glass" and role == "Normal":
                data[:] = (128, 128, 255)
            elif role == "Emissive" and key == "yellow" and "Rescue" in prefix:
                data[:] = (102, 73, 11)
            elif role == "Emissive" and key in {
                "window",
                "glow",
                "floor",
                "shutter",
                "blue",
            }:
                strength = 0.36 + 0.64 * np.exp(
                    -((y / h - 0.24) ** 2 * 5 + (x / w - 0.5) ** 2 * 2)
                )
                if key == "floor":
                    strength = 0.39 + 0.61 * np.exp(
                        -((x / w - 0.5) ** 2 * 8 + (y / h - 0.5) ** 2 * 4)
                    )
                rgb = {
                    "window": (89, 76, 59),
                    "blue": (54, 60, 65),
                    "glow": (114, 88, 62),
                    "floor": (92, 63, 36),
                    "shutter": (67, 49, 32) if "Rescue" in prefix else (44, 36, 24),
                }[key]
                data = strength[:, :, None] * np.array(rgb)
            elif key == "shutter":
                phase = (y % 16) / 16
                seam = np.exp(-(((phase - 0.15) / 0.09) ** 2))
                if role == "BaseColor":
                    data[:, :, :3] = (
                        np.array([221, 224, 220])
                        + (
                            9 * np.sin(phase * 6.283)
                            - 54 * seam
                            - 18 * (y / h) ** 6
                            + 0.12 * (data[:, :, 0] - 94)
                        )[:, :, None]
                    )
                elif role == "Normal":
                    slope = np.gradient(
                        0.42 * np.sin(phase * 6.283) - 1.1 * seam, axis=0
                    )
                    data = (
                        127.5
                        + 127.5
                        * np.stack((0 * x, slope, np.ones_like(x)), axis=2)
                        / np.sqrt(1 + slope**2)[:, :, None]
                    )
                elif role == "AO":
                    data = 255 - 60 * seam
                elif role == "Metallic":
                    data = 35 + 20 * seam
                elif role == "Roughness":
                    data = 146 + 22 * seam
            if key == "wall" and "Power" not in prefix:
                pitch = 10 if "Cargo" in prefix else 24
                ridge = np.exp(-(((x % pitch - pitch / 2) / 1.25) ** 2))
                slope = np.gradient(ridge, axis=1)
                if role == "BaseColor":
                    data[:, :, :3] -= (17 * ridge + 12 * slope)[:, :, None]
                elif role == "Normal":
                    data[:, :, 0] -= 89 * slope
                elif role == "AO":
                    data -= 19 * ridge
                elif role == "Roughness":
                    data += 18 * ridge
            if key == "plinth" and role == "BaseColor":
                rng = np.random.default_rng(124)
                runoff = np.interp(
                    x,
                    np.arange(0, w + 18, 18),
                    rng.uniform(0.45, 1.45, len(range(0, w + 18, 18))),
                )
                dirt = np.exp(-np.maximum(h - atlas.pad - y, 0) / 5) * runoff
                data[:, :, :3] -= dirt[:, :, None] * np.array([40, 42, 44])
            im.paste(Image.fromarray(np.clip(data, 0, 255).astype("uint8")), rect)
        im.save(path)


def edit_test(objects):
    for v in objects["Fascia"].data.vertices:
        v.co.z *= 1.015
    movable = "RoofUnit" if "RoofUnit" in objects else "ServiceDoors"
    for v in objects[movable].data.vertices:
        v.co.x += 0.35
    return "Fascia", movable


def roof(p, lod, w, d, z, *, surface="roof"):
    p["Deck"].box(0, 0, z - 0.38, w, d, 0.38, surface, front="band")
    for s in (-1, 1):
        p["Parapet"].box(0, s * (d / 2 - 0.105), z, w, 0.21, 0.3, "wall")
        p["Parapet"].box(s * (w / 2 - 0.105), 0, z, 0.21, d - 0.42, 0.3, "wall")
        if lod < 2:
            p["Coping"].box(
                0, s * (d / 2 - 0.105), z + 0.3, w + 0.08, 0.29, 0.06, "metal"
            )
            p["Coping"].box(
                s * (w / 2 - 0.105), 0, z + 0.3, 0.29, d - 0.5, 0.06, "metal"
            )
    if not lod and surface == "roof":
        for i in range(1, round(w / 0.65)):
            p["RoofSeams"].box(
                w * (i / round(w / 0.65) - 0.5), 0, z, 0.032, d - 0.42, 0.035, "band"
            )


def unit(p, lod, x, y, z):
    p["RoofUnit"].box(x, y, z, 2.4, 1.52, 0.68, "band", front="louver")
    if lod < 2:
        p["RoofUnit"].box(x, y, z + 0.68, 2.5, 1.62, 0.085, "paint")
        for dx in (-0.55, 0.55):
            p["RoofUnit"].drum(x + dx, y, z + 0.765, 0.44, 0.07, "dark")
            if not lod:
                for i in range(-4, 5):
                    p["RoofUnit"].box(
                        x + dx + i * 0.09,
                        y,
                        z + 0.835,
                        0.021,
                        2 * (0.44**2 - (i * 0.09) ** 2) ** 0.5,
                        0.018,
                        "metal",
                    )


def door(p, lod, x, y, side=1):
    p["ServiceDoors"].box(x, y + 0.04 * side, 0.06, 1.32, 0.08, 2.34, "dark")
    p["ServiceDoors"].box(x, y + 0.09 * side, 0.08, 1.19, 0.04, 2.24, "band")
    if not lod:
        p["Hardware"].box(x - 0.42, y + 0.145 * side, 1.02, 0.22, 0.07, 0.045, "metal")
        p["Hardware"].box(x, y + 0.135 * side, 0.26, 0.85, 0.055, 0.34, "louver")
        p["Hardware"].box(x, y + 0.16 * side, 2.57, 0.7, 0.34, 0.095, "lamp")


def glazing(p, lod, x, y, z, w, h, count):
    if lod >= 2:
        p["Windows"].box(x, y, z, w, 0.09, h, "window")
        return
    p["Glass"].box(x, y, z, w, 0.018, h, "glass")
    for i in range(count + 1):
        p["Mullions"].box(x + w * (i / count - 0.5), y, z, 0.085, 0.14, h, "metal")
    for level in (z - 0.055, z + h):
        p["Sills"].box(x, y, level, w + 0.16, 0.23, 0.055, "paint")
    if not lod:
        p["Mullions"].box(x, y, z + 0.76 * h, w, 0.11, 0.055, "metal")
