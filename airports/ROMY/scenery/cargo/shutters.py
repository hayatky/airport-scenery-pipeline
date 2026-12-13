# SPDX-License-Identifier: GPL-3.0-or-later
from PIL import Image, ImageDraw

from airports.ROMY.scenery.jetway.atlas import CELLS


def slats(folder, prefix):
    x, y, r, b = CELLS["vent"]
    for role, fill, shadow, edge in [
        ("BaseColor", "#a5afb3", "#6e7a80", "#c7cece"),
        ("Normal", (128, 128, 255), (128, 79, 245), (128, 177, 245)),
    ]:
        path = folder / f"{prefix}_{role}.png"
        with Image.open(path) as im:
            draw = ImageDraw.Draw(im)
            draw.rectangle((x, y, r - 1, b - 1), fill)
            for v in range(y + 5, b - 3, 9):
                draw.line((x, v, r - 1, v), shadow, 2)
                draw.line((x, v + 2, r - 1, v + 2), edge)
            im.save(path)
