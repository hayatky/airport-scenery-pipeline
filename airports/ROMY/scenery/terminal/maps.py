# SPDX-License-Identifier: GPL-3.0-or-later
"""Material-specific UV trims. Pixel rectangles use a top-left origin."""

import os
from pathlib import Path

SIZE = 2048  # UV layout units and Trim pixels
BAKE_SIZE = 4096
PAD = 12
WALL = ("wall", "stone", "wood", "deck", "cement", "shell", "iv", "floor")
SIGNS = dict(
    depart="出発口   Departures",
    main="中央口   Main Entrance",
    arrive="到着口   Arrivals",
    bus="路線バス    BUS",
    taxi="タクシー    TAXI",
)
COLORS = dict(
    ridge="#c16040",
    frame="#415159",
    band="#c5b9a4",
    lamp="#fff9e7",
    lobby="#fff3dc",
    vent="#9a9f9e",
    night="#31515f",
    red="#b42c2a",
    lime="#fbefdc",
    al="#abb4b7",
    iron="#443f3d",
    teal="#519da4",
)
CELLS = {k: (0, i * 256, 2048, i * 256 + 256) for i, k in enumerate(SIGNS)}
# Keep the long entrance signs full width. Share the bus/taxi rows.
CELLS.update(
    bus=(0, 768, 1408, 1024),
    taxi=(0, 1024, 1408, 1280),
    info=(1408, 768, 2048, 1024),
    toilets=(1408, 1024, 2048, 1280),
)
SIGNS.update(info="案内板", toilets="← Toilets →")
for i, k in enumerate(COLORS):
    x, y = i % 4 * 512, 1280 + i // 4 * 256
    CELLS[k] = (x, y, x + 512, y + 256)
# Share the lamp swatch with the plaster lit by the entrance fixtures.
CELLS.update(lamp=(1536, 1280, 1792, 1536), entry=(1792, 1280, 2048, 1536))
COLORS["entry"] = "#efe6d6"
FAR = dict(
    tile=(0, 0, 2048, 1024), night=(0, 1024, 2048, 1536), wall=(0, 1536, 2048, 2048)
)
CHANNELS = {
    "BaseColor": ("RGBA", "#ffffff"),
    "Normal": ("RGB", (128, 128, 255)),
    "Roughness": ("L", 178),
    "Metallic": ("L", 0),
    "AO": ("L", 255),
    "Emissive": ("RGB", 0),
}


def font_path():
    fonts = [Path("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc")]
    if windir := os.environ.get("WINDIR"):
        fonts.extend(
            Path(windir) / "Fonts" / name
            for name in ("meiryob.ttc", "YuGothB.ttc", "meiryo.ttc")
        )
    return next((p for p in fonts if p.is_file()), None)


def generate(folder, prefix="T_ROMY_Terminal"):
    from PIL import (
        Image,
        ImageChops,
        ImageDraw,
        ImageEnhance,
        ImageFilter,
        ImageFont,
        ImageOps,
    )

    folder.mkdir(exist_ok=True, parents=True)

    def path(role, key):
        return folder / f"{prefix}_{role}_{key}.png"

    def blank(size=SIZE):
        return {
            k: Image.new(mode, (size, size), value)
            for k, (mode, value) in CHANNELS.items()
        }

    def save(role, images):
        for key, im in images.items():
            im.save(path(role, key))

    for role in ("Roof", "Wall"):
        ao = path(role, "AO")
        with Image.open(ao) as im:
            filtered = im.convert("L").filter(ImageFilter.GaussianBlur(1.3))
        filtered.point(lambda v: max(0, 255 - 1.25 * (255 - v))).save(ao)
    roof_path = path("Roof", "BaseColor")
    with Image.open(roof_path) as image:
        clay = image.convert("RGB")
    # Expand the natural range of the four clays while retaining the lime.
    ImageEnhance.Color(ImageEnhance.Contrast(clay).enhance(1.12)).enhance(1.06).save(
        roof_path
    )
    wall_path = path("Wall", "BaseColor")
    with Image.open(wall_path) as image:
        wall_color = image.convert("RGB")
    width, height = BAKE_SIZE, BAKE_SIZE // len(WALL)

    def strip(key):
        y = WALL.index(key) * height
        return (0, y, width, y + height)

    shell = wall_color.crop(strip("shell"))
    wood = ImageEnhance.Contrast(wall_color.crop(strip("wood"))).enhance(1.35)
    wall_color.paste(Image.blend(wood, shell, 0.33), strip("wood"))
    deck = wall_color.crop(strip("deck"))
    wall_color.paste(
        ImageChops.multiply(
            deck, shell.convert("L").point(lambda n: min(255, n + 24)).convert("RGB")
        ),
        strip("deck"),
    )
    with Image.open(path("Wall", "AO")) as ao:
        joints = ao.crop(strip("stone")).point(lambda v: 176 + v * 0.31).convert("RGB")
    wall_color.paste(
        ImageChops.multiply(wall_color.crop(strip("stone")), joints), strip("stone")
    )
    for key in ("wall", "cement", "shell"):
        # Stretch noise from this finish along gravity for subtle runoff.
        patch = wall_color.crop(strip(key))
        streaks = (
            ImageOps.autocontrast(patch.convert("L").resize((512, 8)))
            .resize(patch.size)
            .point(lambda v: 230 + min(25, v * 0.14))
        )
        wall_color.paste(
            ImageChops.multiply(
                ImageEnhance.Contrast(patch).enhance(1.55), streaks.convert("RGB")
            ),
            strip(key),
        )
    wall_color.save(wall_path)
    trim = blank()
    color, normal, rough, metal, _, emit = map(ImageDraw.Draw, trim.values())
    with Image.open(path("Wall", "BaseColor")) as im:
        grain = im.crop((0, 0, 2048, 256)).convert("L")
    for i, (key, tone) in enumerate(COLORS.items()):
        x, y, r, b = CELLS[key]
        rect = x, y, r - 1, b - 1
        color.rectangle(rect, tone)
        if key in ("frame", "al", "vent", "iron", "band"):
            metal.rectangle(rect, 180)
            rough.rectangle(rect, 93)
        if key in ("lamp", "lobby"):
            emit.rectangle(rect, "#ffe6bd" if key == "lamp" else "#dfbd90")
        if key == "entry":
            emit.rectangle(rect, "#a78762")
        if key == "lobby":
            paving = wall_color.crop(strip("floor")).resize((512, 256))
            trim["BaseColor"].paste(
                Image.blend(paving, Image.new("RGB", paving.size, tone), 0.78), (x, y)
            )
            rough.rectangle(rect, 98)
        if key == "red":  # Extruded terminal lettering
            emit.rectangle(rect, "#87281b")
        if key == "vent":
            for v in range(y + 24, b - 18, 14):
                color.line((x + 24, v, r - 24, v), "#374650", 7)
                normal.line((x + 24, v, r - 24, v), (128, 210, 225), 4)
        if key == "night":
            for j in range(18, 490, 40):
                color.rectangle((x + j, y + 22, x + j + 34, b - 22), "#52717a")
                if j % 3:
                    emit.rectangle((x + j, y + 22, x + j + 34, b - 22), "#71482d")
        if key not in ("lamp", "lobby"):
            tile = trim["BaseColor"].crop((x, y, r, b)).convert("RGB")
            relief = ImageOps.autocontrast(
                grain.crop((i * 100, 0, i * 100 + r - x, b - y))
            ).point(lambda v: 237 + v * 0.07)
            trim["BaseColor"].paste(
                ImageChops.multiply(tile, relief.convert("RGB")), (x, y)
            )
    font = (
        ImageFont.truetype(str(font_path()), 210)
        if font_path()
        else ImageFont.load_default(size=160)
    )
    for key, label in SIGNS.items():
        if not font_path():
            label = (
                "Info"
                if key == "info"
                else label
                if key == "toilets"
                else label.split(maxsplit=1)[1]
            )
        x, y, r, b = CELLS[key]
        color.rectangle(
            (x, y, r - 1, b - 1), "#155c67" if key in ("bus", "taxi") else "#203e48"
        )
        left, t, w, h = font.getbbox(label)
        mask = Image.new("L", (w - left, h - t))
        ImageDraw.Draw(mask).text((-left, -t), label, font=font, fill=255)
        width = int((r - x) * 0.84)
        height = (
            min(146, round(mask.height * width / mask.width))
            if key == "toilets"
            else 146
        )
        mask = mask.resize((width, height), Image.Resampling.LANCZOS)
        for channel, tone in (("BaseColor", "#fffcf2"), ("Emissive", "#dbc399")):
            trim[channel].paste(
                tone, ((x + r - width) // 2, (y + b - height) // 2), mask
            )
    save("Trim", trim)
    glass = blank(512)
    glass["BaseColor"].paste((196, 212, 222, 42), (0, 0, 512, 512))
    glass["Roughness"].paste(26, (0, 0, 512, 512))
    save("Glass", glass)
    far = blank(1024)
    for key, im in far.items():
        with Image.open(path("Roof", key)) as roof:
            patch = roof.resize((32, 64), Image.Resampling.LANCZOS)
            for x in range(0, 1024, 32):
                for y in range(0, 512, 64):
                    im.paste(patch, (x, y))
        with Image.open(path("Wall", key)) as wall:
            im.paste(wall.crop(strip("wall")).resize((1024, 256)), (0, 768))
        for j in range(6):
            im.paste(trim[key].crop(CELLS["night"]).resize((171, 256)), (j * 171, 512))
    save("Lod3", far)
