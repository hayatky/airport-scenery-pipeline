# SPDX-License-Identifier: GPL-3.0-or-later
"""Atlas coordinates in pixels from the top left. Blender reads this without PIL."""

from random import Random

SIZE = 2048


def clear_msfs_glass(folder, prefix):
    """Store tint in ALBD and leave opacity and roughness to glTF factors."""
    from PIL import Image

    for suffix, color in (("ALBD", (211, 222, 228, 255)), ("COMP", (255, 255, 0))):
        path = folder / f"{prefix}_{suffix}.png"
        with Image.open(path) as image:
            atlas = image.copy()
        for key, rect in CELLS.items():
            if key.startswith("glass"):
                atlas.paste(color, rect)
        atlas.save(path)


def mask_msfs_emission(path):
    """Keep the handle dark and reserve the upper right of red for the wind vane."""
    from PIL import Image

    with Image.open(path) as image:
        emission = image.copy()
    emission.paste(0, CELLS["door"])
    x, y, r, b = CELLS["red"]
    emission.paste(0, ((x + r) // 2, y, r, (y + b) // 2))
    # Boost only the packed MSFS map. Preserve black pixels and the shared LIT source.
    # Lamp red already clips at 255. Light the inward-facing caps separately.
    for key, rgb in {
        "lamp": (255, 245, 215),
        "cab_ceiling": (240, 205, 145),
        "cab_floor": (190, 155, 105),
        "console": (222, 183, 128),
    }.items():
        emission.paste(rgb, CELLS[key])
    region = CELLS["screen"]
    screen = emission.crop(region)
    emission.paste((190, 155, 105), region)
    emission.paste(
        screen.point(lambda v: min(255, v * 3)),
        region,
        screen.convert("L").point(lambda v: 255 if v else 0),
    )
    for key, rect in CELLS.items():
        if key.startswith("glass"):
            emission.paste(0, rect)
    emission.save(path)


def light_console_surfaces(mesh):
    """Use the warm console trim on desk sides, tops and monitor backs in MSFS only."""
    x, y, r, b = CELLS["console"]
    for loop in mesh.uv_layers.active.data:
        u, v = loop.uv
        px, py = u * SIZE, (1 - v) * SIZE
        for key in ("frame", "seat", "fascia"):
            left, top, right, bottom = CELLS[key]
            if left < px < right and top < py < bottom:
                s = (px - left - 8) / (right - left - 16)
                t = (py - top - 8) / (bottom - top - 16)
                loop.uv = (
                    (x + 8 + s * (r - x - 16)) / SIZE,
                    1 - (y + 8 + t * (b - y - 16)) / SIZE,
                )
                break


def separate_unlit_red(mesh):
    x, y, r, b = CELLS["red"]
    for loop in mesh.uv_layers.active.data:
        u, v = loop.uv
        if x < u * SIZE < r and y < (1 - v) * SIZE < b:
            loop.uv = ((u + r / SIZE) / 2, (v + 1 - y / SIZE) / 2)


CELLS = {
    "wall": (0, 0, 1024, 448),
    "band": (0, 448, 1024, 544),
    "frame": (0, 544, 1024, 640),
    "rail": (0, 640, 1024, 736),
    "roof": (0, 736, 1024, 1024),
    "ivory": (0, 1024, 1024, 1536),
    "base": (0, 1536, 512, 1792),
    "farFront": (512, 1536, 640, 1792),
    "farBack": (640, 1536, 768, 1792),
    "farLeft": (768, 1536, 896, 1792),
    "farRight": (896, 1536, 1024, 1792),
    "fascia": (0, 1792, 1024, 2048),
    "window": (1024, 896, 1280, 1248),
    "night": (1280, 896, 1536, 1248),
    "vent": (1536, 896, 1792, 1248),
    "door": (1792, 896, 2048, 1248),
    "screen": (1024, 1248, 1536, 1488),
    "console": (1536, 1248, 1728, 1488),
    "cab_floor": (1728, 1248, 1888, 1488),
    "cab_ceiling": (1888, 1248, 2048, 1488),
    "distant": (1024, 1488, 1536, 2000),
    "equipment": (1536, 1488, 1792, 1744),
    "seat": (1792, 1488, 2048, 1744),
    "red": (1536, 1744, 1792, 2000),
    "lamp": (1792, 1744, 2048, 2000),
}
for i in range(12):
    x, y = 1024 + i % 4 * 256, i // 4 * 256
    CELLS[f"glass{i}"] = (x, y, x + 256, y + 256)
    CELLS[f"post{i}"] = (1024 + i * 85, 768, 1109 + i * 85, 896)


def generate(folder, prefix):
    from PIL import Image, ImageDraw

    folder.mkdir(parents=True, exist_ok=True)
    rng = Random(50)
    images = {
        role: Image.new(mode, (SIZE, SIZE), value)
        for role, mode, value in [
            ("BaseColor", "RGBA", "#dddcd1"),
            ("Normal", "RGB", (128, 128, 255)),
            ("Roughness", "L", 174),
            ("Metallic", "L", 0),
            ("AO", "L", 255),
            ("Emissive", "RGB", 0),
        ]
    }
    color, normal, rough, metal, ao, emit = map(ImageDraw.Draw, images.values())
    palette = {
        "wall": ("#e4e1d5", 195, 0),
        "band": ("#adb7b8", 113, 105),
        "frame": ("#35434b", 92, 145),
        "rail": ("#c2c9ca", 85, 190),
        "roof": ("#4b5965", 123, 118),
        "ivory": ("#eeeade", 164, 0),
        "base": ("#acaea8", 205, 0),
        "fascia": ("#88979e", 108, 156),
        "window": ("#345363", 44, 15),
        "night": ("#46616a", 54, 8),
        "vent": ("#b4bfbd", 149, 95),
        "door": ("#76878a", 128, 98),
        "screen": ("#122836", 45, 0),
        "cab_floor": ("#4b5965", 123, 118),
        "cab_ceiling": ("#eeeade", 164, 0),
        "console": ("#404c53", 140, 42),
        "distant": ("#304858", 65, 20),
        "equipment": ("#edece4", 116, 18),
        "seat": ("#1e3041", 210, 0),
        "red": ("#bc301e", 68, 0),
        "lamp": ("#fff6db", 86, 0),
    }
    for name, (x, y, r, b) in CELLS.items():
        rect = (x, y, r - 1, b - 1)
        if name.startswith("far"):
            color.rectangle(rect, "#e4e1d5")
            for level, z in enumerate((4.26, 8.37, 12.65, 16.92, 20.22)):
                line = round(b - 8 - (z + 0.8) * 240 / 21.5)
                color.rectangle((x, line - 2, r - 1, line), "#aab5b8")
                for offset in {
                    "farFront": [34, 94],
                    "farBack": [40, 88] if level >= 2 else [],
                    "farLeft": [35],
                    "farRight": [93],
                }[name]:
                    pane = (x + offset - 7, line + 9, x + offset + 7, line + 28)
                    color.rectangle(pane, "#395963")
                    if level == 2:
                        emit.rectangle(pane, "#926f48")
            continue
        if name.startswith("glass"):
            tint, ro, me = (37, 76, 105, 99), 34, 0
            emit.rectangle(rect, "#42392e")
            for j in range(y, b):
                color.line((x, j, r - 1, j), (*tint[:3], 92 + (j - y) // 7))
        else:
            tint, ro, me = palette["frame" if name.startswith("post") else name]
            color.rectangle(rect, tint)
        rough.rectangle(rect, ro)
        metal.rectangle(rect, me)
        if name in {"red", "lamp", "night", "distant"}:
            emit.rectangle(
                rect,
                {
                    "red": "#ff3319",
                    "lamp": "#ffe3ae",
                    "night": "#926f48",
                    "distant": "#44382a",
                }[name],
            )
        if name in {"window", "night", "door", "distant"}:
            color.rectangle(rect, outline="#283940", width=18)
            emit.rectangle(rect, outline="black", width=18)
            for draw, ink in [(color, "#293940"), (emit, "black")]:
                draw.line((x, y + 83, r - 1, y + 83), ink, 7)
                if name == "door":
                    draw.rectangle((x + 42, y + 52, r - 42, y + 149), "#293940")
                    draw.rectangle((r - 54, y + 184, r - 33, y + 194), "#ced4d5")
        if name in {"vent", "console"}:
            for j in range(y + 24, b - 18, 16):
                color.rectangle((x + 22, j, r - 22, j + 6), "#687676")
                normal.line((x + 22, j, r - 22, j), (128, 202, 231), 3)
                ao.line((x + 22, j + 5, r - 22, j + 5), 136, 3)
        if name == "screen":
            for draw in (color, emit):
                for radius in (26, 50, 74, 98):
                    draw.ellipse(
                        (
                            x + 135 - radius,
                            y + 120 - radius,
                            x + 135 + radius,
                            y + 120 + radius,
                        ),
                        outline="#36bdb4",
                        width=3,
                    )
                draw.line((x + 135, y + 120, x + 201, y + 62), "#7cfaca", 4)
                for j in range(12):
                    draw.line(
                        (
                            x + 266,
                            y + 30 + j * 16,
                            r - 35 - j % 4 * 22,
                            y + 30 + j * 16,
                        ),
                        "#f5c47e" if j % 4 == 0 else "#78d6ff",
                        6,
                    )
    for _ in range(48000):
        x, y = rng.randrange(1024), rng.randrange(448)
        color.point((x, y), rng.choice(["#dedace", "#ebe8de"]))
        rough.point((x, y), rng.randrange(172, 208))
    for x in range(126, 1024, 128):
        color.line((x, 0, x, 447), "#bfbeb6", 2)
        normal.line((x - 1, 0, x - 1, 447), (192, 128, 237), 2)
        normal.line((x + 1, 0, x + 1, 447), (64, 128, 237), 2)
        ao.line((x, 0, x, 447), 185, 4)
    for y in (112, 224, 336):
        color.line((0, y, 1023, y), "#c7c5bc", 2)
        normal.line((0, y - 1, 1023, y - 1), (128, 65, 238), 2)
        normal.line((0, y + 1, 1023, y + 1), (128, 191, 238), 2)
        ao.line((0, y, 1023, y), 196, 4)
    for y in range(32):
        ao.line((0, y, 1023, y), 159 + 3 * y)
    for role, im in images.items():
        im.save(folder / f"{prefix}_{role}.png")
