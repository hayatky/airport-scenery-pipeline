# SPDX-License-Identifier: GPL-3.0-or-later
"""Material-specific UV trims. Pixel rectangles use a top-left origin."""

import os
from pathlib import Path

SIZE = 2048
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
    shop="#bc743a",
    vent="#9a9f9e",
    night="#31515f",
    red="#b42c2a",
    lime="#fbefdc",
    al="#abb4b7",
    iron="#443f3d",
    teal="#14616a",
)
CELLS = {k: (0, i * 256, 2048, i * 256 + 256) for i, k in enumerate(SIGNS)}
for i, k in enumerate(COLORS):
    x, y = i % 4 * 512, 1280 + i // 4 * 256
    CELLS[k] = (x, y, x + 512, y + 256)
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
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

    folder.mkdir(exist_ok=True, parents=True)

    def path(role, key):
        return folder / f"{prefix}_{role}_{key}.png"

    def blank():
        return {
            k: Image.new(mode, (SIZE, SIZE), value)
            for k, (mode, value) in CHANNELS.items()
        }

    def save(role, images):
        for key, im in images.items():
            im.save(path(role, key))

    for role in ("Roof", "Wall"):
        ao = path(role, "AO")
        with Image.open(ao) as im:
            filtered = im.convert("L").filter(ImageFilter.GaussianBlur(1.6))
        filtered.save(ao)
    # Weathered pale soffits retain the direction and knots of the timber bake.
    wall_path = path("Wall", "BaseColor")
    with Image.open(wall_path) as image:
        wall_color = image.convert("RGB")
    wood = wall_color.crop((0, 512, 2048, 768))
    shell = wall_color.crop((0, 1280, 2048, 1536))
    wall_color.paste(Image.blend(wood, shell, 0.43), (0, 512))
    deck = wall_color.crop((0, 768, 2048, 1024))
    wall_color.paste(
        ImageChops.multiply(
            deck, shell.convert("L").point(lambda n: min(255, n + 24)).convert("RGB")
        ),
        (0, 768),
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
        if key in ("lamp", "shop"):
            emit.rectangle(rect, "#ffe6bd" if key == "lamp" else "#ffbc79")
        if key == "red":  # Extruded terminal lettering
            emit.rectangle(rect, "#c44431")
        if key == "vent":
            for v in range(y + 24, b - 18, 14):
                color.line((x + 24, v, r - 24, v), "#374650", 7)
                normal.line((x + 24, v, r - 24, v), (128, 210, 225), 4)
        if key == "night":
            for j in range(18, 490, 40):
                color.rectangle((x + j, y + 22, x + j + 34, b - 22), "#52717a")
                if j % 3:
                    emit.rectangle((x + j, y + 22, x + j + 34, b - 22), "#71482d")
        if key not in ("lamp", "shop"):
            tile = trim["BaseColor"].crop((x, y, r, b)).convert("RGB")
            relief = ImageOps.autocontrast(
                grain.crop((i * 100, 0, i * 100 + 512, 256))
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
            label = label.split(maxsplit=1)[1]
        x, y, r, b = CELLS[key]
        color.rectangle(
            (x, y, r - 1, b - 1), "#155c67" if key in ("bus", "taxi") else "#203e48"
        )
        left, t, w, h = font.getbbox(label)
        mask = Image.new("L", (w - left, h - t))
        ImageDraw.Draw(mask).text((-left, -t), label, font=font, fill=255)
        mask = mask.resize((1720, 146), Image.Resampling.LANCZOS)
        for channel, tone in (("BaseColor", "#fffcf2"), ("Emissive", "#ffe8c6")):
            trim[channel].paste(tone, (164, y + 55), mask)
    save("Trim", trim)
    glass = blank()
    glass["BaseColor"].paste((48, 106, 123, 57), (0, 0, SIZE, SIZE))
    glass["Roughness"].paste(21, (0, 0, SIZE, SIZE))
    save("Glass", glass)
    far = blank()
    for key, im in far.items():
        with Image.open(path("Roof", key)) as roof:
            # Preserve the average lime/clay balance on long, unsplit far slopes.
            patch = roof.resize((64, 128), Image.Resampling.LANCZOS)
            for x in range(0, 2048, 64):
                for y in range(0, 1024, 128):
                    im.paste(patch, (x, y))
        with Image.open(path("Wall", key)) as wall:
            im.paste(wall.crop((0, 0, 2048, 256)).resize((2048, 512)), (0, 1536))
        for j in range(6):
            im.paste(trim[key].crop(CELLS["night"]).resize((342, 512)), (j * 342, 1024))
    save("Lod3", far)
