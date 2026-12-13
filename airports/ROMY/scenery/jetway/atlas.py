# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared trim sheet. Pixel bounds exclude the right and bottom edges."""

SIZE = 2048
PAD = 16
CELLS = {
    "wall": (0, 0, 1024, 512),
    "band": (0, 512, 1024, 704),
    "frame": (0, 704, 1024, 832),
    "roof": (0, 832, 1024, 1344),
    "rib": (0, 1344, 1024, 1792),
    "rubber": (0, 1792, 1024, 2048),
    "glass": (1024, 0, 2048, 448),
    "night": (1024, 448, 2048, 704),
    "lamp": (1024, 704, 1536, 832),
    "red": (1536, 704, 2048, 832),
    "vent": (1024, 832, 2048, 1216),
    "stripe": (1024, 1216, 2048, 1440),
    "sign": (1024, 1440, 2048, 1664),
    "office": (1024, 1664, 2048, 2048),
}
STRETCH = {"vent", "night", "sign", "office", "stripe"}


def paint(folder, prefix, title, band):
    from PIL import Image, ImageDraw, ImageFont

    folder.mkdir(parents=True, exist_ok=True)
    images = {
        role: Image.new(mode, (SIZE, SIZE), value)
        for role, mode, value in [
            ("BaseColor", "RGBA", "#edece5"),
            ("Normal", "RGB", (128, 128, 255)),
            ("Roughness", "L", 184),
            ("Metallic", "L", 0),
            ("AO", "L", 255),
            ("Emissive", "RGB", 0),
        ]
    }
    color, normal, rough, metal, ao, emit = map(ImageDraw.Draw, images.values())
    palette = dict(
        band=band,
        frame="#59676e",
        roof="#bac1c2",
        rubber="#31353b",
        glass=(46, 102, 125, 92),
        night="#334c59",
        lamp="#fff4d6",
        red="#bf2823",
        vent="#9ba6af",
        stripe="#ffbb23",
        sign="#17405a",
        office="#384d59",
    )
    for key, (x, y, r, b) in CELLS.items():
        rect = x, y, r - 1, b - 1
        if key in palette:
            color.rectangle(rect, palette[key])
        if key in {"band", "frame", "roof", "vent", "rib"}:
            metal.rectangle(rect, 145)
            rough.rectangle(rect, 106)
        if key in {"glass", "night", "office"}:
            rough.rectangle(rect, 49)
        if key in {"lamp", "red"}:
            emit.rectangle(rect, "#ffdfac" if key == "lamp" else "#ff2106")
        if key in {"wall", "roof", "rib"}:
            for u in range(x + 32, r - 6, 26 if key == "rib" else 128):
                color.line(
                    (u, y, u, b - 1), "#adb3b6" if key == "rib" else "#bcbfbb", 2
                )
                normal.line((u - 2, y, u - 2, b - 1), (77, 128, 244), 2)
                normal.line((u + 2, y, u + 2, b - 1), (179, 128, 244), 2)
                ao.line((u, y, u, b - 1), 181, 2)
        if key == "vent":
            for v in range(y + 28, b - 24, 22):
                color.line((x + 30, v, r - 30, v), "#344751", 12)
                normal.line((x + 30, v, r - 30, v), (128, 191, 238), 5)
        if key == "stripe":
            for u in range(x + 128, r, 128):
                color.polygon(
                    [(u, y), (u + 60, y), (u - 40, b - 1), (u - 100, b - 1)], "#262934"
                )
        if key == "sign":
            font = ImageFont.load_default(size=124)
            for layer, ink in [(color, "#ffffff"), (emit, "#ffdc90")]:
                layer.text(
                    ((x + r) / 2, (y + b) / 2), title, font=font, fill=ink, anchor="mm"
                )
        if key in {"night", "office"}:
            for i in range(10 if key == "night" else 3):
                step = 98 if key == "night" else 325
                u = x + 30 + step * i
                pane = (u, y + 36, u + step - 14, b - 36)
                color.rectangle(pane, "#527786")
                if i % 3 != 1:
                    emit.rectangle(pane, "#976f43" if key == "night" else "#795637")
    for role, im in images.items():
        im.save(folder / f"{prefix}_{role}.png")
