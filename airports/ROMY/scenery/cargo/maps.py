# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.ROMY.scenery.jetway.atlas import CELLS as CELLS
from airports.ROMY.scenery.jetway.atlas import PAD as PAD
from airports.ROMY.scenery.jetway.atlas import SIZE as SIZE
from airports.ROMY.scenery.jetway.atlas import STRETCH as STRETCH
from airports.ROMY.scenery.jetway.atlas import paint


def generate(folder, prefix):
    paint(folder, prefix, "CARGO", "#235377")
    # One 24 x 9 table per slope. Silver rails and recessed cell seams.
    from PIL import Image, ImageDraw

    x, y, r, b = CELLS["roof"]
    for role, fill, rail in [
        ("BaseColor", "#132f50", "#9bafbb"),
        ("Normal", (128, 128, 255), (128, 128, 255)),
        ("Metallic", 55, 195),
        ("Roughness", 57, 121),
        ("AO", 255, 192),
    ]:
        path = folder / f"{prefix}_{role}.png"
        with Image.open(path) as im:
            draw = ImageDraw.Draw(im)
            draw.rectangle((x, y, r - 1, b - 1), fill)
            for n, vertical in [(24, True), (9, False)]:
                for i in range(n + 1):
                    u = (
                        round(x + PAD + i * (r - x - 2 * PAD) / n)
                        if vertical
                        else round(y + PAD + i * (b - y - 2 * PAD) / n)
                    )
                    for offset in (-2, 0, 2):
                        c = rail
                        if role == "Normal":
                            c = (
                                (128 + offset * 32, 128, 246)
                                if vertical
                                else (128, 128 - offset * 32, 246)
                            )
                        elif offset:
                            c = fill
                        pos = u + offset
                        draw.line(
                            (pos, y, pos, b - 1) if vertical else (x, pos, r - 1, pos),
                            c,
                            2,
                        )
                    if role == "BaseColor" and i < n:
                        for k in range(1, 6):
                            pos = u + round(
                                k
                                * ((r - x - 2 * PAD) if vertical else (b - y - 2 * PAD))
                                / (6 * n)
                            )
                            draw.line(
                                (pos, y, pos, b - 1)
                                if vertical
                                else (x, pos, r - 1, pos),
                                "#375675",
                            )
            im.save(path)

    # Roll-up slats share the louvre trim with the HVAC grille.
    from airports.ROMY.scenery.cargo.shutters import slats

    slats(folder, prefix)
