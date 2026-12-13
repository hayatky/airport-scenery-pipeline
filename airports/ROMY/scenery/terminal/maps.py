# SPDX-License-Identifier: GPL-3.0-or-later
"""Pixel rectangles, top-left origin. Keep Pillow out of Blender imports."""

import os
from pathlib import Path
from random import Random

SIZE = 2048
PAD = 16
CELLS = {
    "tile": (0, 0, 1024, 896),
    "ridge": (0, 896, 1024, 1024),
    "stone": (0, 1024, 1024, 1472),
    "wall": (0, 1472, 1024, 1728),
    "frame": (0, 1728, 1024, 1856),
    "band": (0, 1856, 1024, 2048),
    "glass": (1024, 0, 2048, 448),
    "name": (1024, 448, 2048, 672),
    "apron": (1024, 672, 2048, 864),
    "depart": (1024, 864, 2048, 1024),
    "main": (1024, 1024, 2048, 1184),
    "arrive": (1024, 1184, 2048, 1344),
    "night": (1024, 1344, 2048, 1664),
    "lamp": (1024, 1664, 1536, 1792),
    "shop": (1536, 1664, 2048, 1792),
    "vent": (1024, 1792, 1536, 2048),
    "floor": (1536, 1792, 2048, 2048),
}
SIGNS = {
    "name": ("宮 古 空 港", "MIYAKO AIRPORT"),
    "apron": ("M I Y A K O", "M I Y A K O"),
    "depart": ("出発口   Departures", "Departures"),
    "main": ("中央口   Main Entrance", "Main Entrance"),
    "arrive": ("到着口   Arrivals", "Arrivals"),
}


def generate(folder, prefix):
    from PIL import Image, ImageDraw, ImageFont

    folder.mkdir(parents=True, exist_ok=True)
    images = {
        role: Image.new(mode, (SIZE, SIZE), value)
        for role, mode, value in [
            ("BaseColor", "RGBA", "#ede9de"),
            ("Normal", "RGB", (128, 128, 255)),
            ("Roughness", "L", 182),
            ("Metallic", "L", 0),
            ("AO", "L", 255),
            ("Emissive", "RGB", 0),
        ]
    }
    color, normal, rough, metal, ao, emit = map(ImageDraw.Draw, images.values())
    palette = {
        "ridge": "#aa4328",
        "frame": "#344752",
        "band": "#b4c5c7",
        "glass": (43, 98, 116, 73),
        "night": "#315262",
        "lamp": "#fff6de",
        "shop": "#c47d44",
        "vent": "#a9b2b4",
        "floor": "#c7bfb2",
        "stone": "#d5c5ae",
    }
    fonts = [Path("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc")]
    if windir := os.environ.get("WINDIR"):
        windows = Path(windir) / "Fonts"
        fonts.extend(
            windows / name
            for name in ("meiryob.ttc", "meiryo.ttc", "YuGothB.ttc", "msgothic.ttc")
        )
    font_path = next((path for path in fonts if path.is_file()), None)
    font = (
        ImageFont.truetype(str(font_path), 128)
        if font_path
        else ImageFont.load_default(size=96)
    )
    for key, (x, y, r, b) in CELLS.items():
        rect = x, y, r - 1, b - 1
        if key in palette:
            color.rectangle(rect, palette[key])
        if key in {"band", "frame", "vent"}:
            metal.rectangle(rect, 165)
            rough.rectangle(rect, 99)
        if key in {"glass", "night"}:
            rough.rectangle(rect, 44)
        if key in SIGNS:
            title, fallback = SIGNS[key]
            label = title if font_path else fallback
            left, top, right, bottom = font.getbbox(label)
            ink = Image.new("L", (right - left, bottom - top))
            ImageDraw.Draw(ink).text((-left, -top), label, font=font, fill=255)
            mask = ink.resize((r - x - 100, b - y - 60), Image.Resampling.LANCZOS)
            large = key in {"name", "apron"}
            color.rectangle(rect, "#f7efe0" if large else "#124157")
            images["BaseColor"].paste(
                "#a62e23" if large else "#fff9dc", (x + 50, y + 30), mask
            )
            images["Emissive"].paste(
                "#982b11" if large else "#ffd896", (x + 50, y + 30), mask
            )
        if key in {"lamp", "shop"}:
            emit.rectangle(rect, "#ffe3b1" if key == "lamp" else "#ffb266")
        if key == "night":
            for j in range(32, 992, 80):
                pane = x + j, y + 44, x + j + 66, b - 46
                color.rectangle(pane, "#537480")
                if j % 3:
                    emit.rectangle(pane, "#a57747")
        if key == "vent":
            for i in range(y + 28, b - 24, 12):
                color.line((x + 26, i, r - 26, i), "#425257", 6)
                normal.line((x + 26, i, r - 26, i), (128, 200, 232), 3)
    rng = Random(11)
    for y in range(0, 896, 12):
        for x in range(0, 1024, 12):
            v = rng.randrange(-12, 13)
            color.rectangle(
                (x, y, min(x + 11, 1023), min(y + 11, 895)), (189 + v, 77 + v, 44 + v)
            )
            rough.rectangle(
                (x, y, min(x + 11, 1023), min(y + 11, 895)), rng.randrange(137, 184)
            )
        color.line((0, y, 1023, y), "#863725")
        normal.line((0, y, 1023, y), (128, 65, 238))
        ao.line((0, y, 1023, y), 184)
    for x in range(0, 1024, 12):
        for j, n in enumerate([57, 78, 108, 148, 178, 199]):
            if x + j >= 1024:
                break
            normal.line(
                (x + j, 0, x + j, 895),
                (n, 128, round(128 + (127**2 - (n - 128) ** 2) ** 0.5)),
            )
        color.line((x + 2, 0, x + 2, 895), "#e49264", 2)
        if x + 6 < 1024:
            ao.line((x + 6, 0, x + 6, 895), 191)
    for y in range(1024, 1472, 56):
        color.line((0, y, 1023, y), "#ac9e88", 2)
        for x in range(y % 112, 1024, 112):
            color.line((x, y, x, y + 55), "#ad9e89", 2)
    for role, image in images.items():
        image.save(folder / f"{prefix}_{role}.png")
