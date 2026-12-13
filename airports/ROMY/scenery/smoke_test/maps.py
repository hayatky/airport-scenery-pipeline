# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw a shared calibration atlas. Coordinates are pixels from the top left."""

from pathlib import Path

from PIL import Image, ImageDraw


def generate(folder: Path, prefix: str):
    folder.mkdir(parents=True, exist_ok=True)
    size = (1024, 1024)
    base = Image.new("RGBA", size, "#bec9cb")
    draw = ImageDraw.Draw(base)
    for y in range(8):
        for x in range(8):
            if (x + y) % 2:
                draw.rectangle((x * 96, y * 96, x * 96 + 95, y * 96 + 95), "#9badb4")
    draw.polygon(
        [
            (384, 60),
            (530, 230),
            (430, 230),
            (430, 455),
            (338, 455),
            (338, 230),
            (238, 230),
        ],
        "#164369",
    )
    draw.rectangle((48, 50, 128, 130), "#df5126")
    draw.rectangle((640, 50, 720, 130), "#048172")
    draw.rectangle((160, 540, 608, 614), "#3f4c58")
    draw.rectangle((215, 666, 553, 710), "#ffba47")
    draw.rectangle((800, 0, 1023, 220), (68, 152, 188, 85))
    draw.rectangle((800, 240, 1023, 460), "#214c62")
    draw.rectangle((800, 480, 1023, 700), "#364556")
    draw.rectangle((800, 720, 1023, 1023), "#e9e6dc")
    normal = Image.new("RGB", size, (128, 128, 255))
    bevel = ImageDraw.Draw(normal)
    # Raised bar with outward facing bevels, +V points up.
    for edge, color in zip(
        [(160, 540), (608, 540), (608, 614), (160, 614)],
        [(128, 218, 218), (218, 128, 218), (128, 37, 218), (37, 128, 218)],
        strict=True,
    ):
        x, y = edge
        horizontal = (x == 160) == (y == 540)
        u, v = (768 - x, y) if horizontal else (x, 1154 - y)

        def inset(a, b):
            return (a + 16 if a < 384 else a - 16, b + 16 if b < 577 else b - 16)

        bevel.polygon([edge, (u, v), inset(u, v), inset(x, y)], color)
    rough = Image.new("L", size, 190)
    ImageDraw.Draw(rough).rectangle((800, 0, 1023, 220), 35)
    metal = Image.new("L", size, 0)
    ImageDraw.Draw(metal).rectangle((160, 540, 608, 614), 255)
    ao = Image.new("L", size, 255)
    ImageDraw.Draw(ao).rectangle((160, 615, 608, 628), 130)
    emit = Image.new("RGB", size, "black")
    ImageDraw.Draw(emit).rectangle((215, 666, 553, 710), "#ff9519")
    for name, im in dict(
        BaseColor=base,
        Normal=normal,
        Roughness=rough,
        Metallic=metal,
        AO=ao,
        Emissive=emit,
    ).items():
        im.save(folder / f"{prefix}_{name}.png")
