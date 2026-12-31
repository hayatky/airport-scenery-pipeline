# SPDX-License-Identifier: GPL-3.0-or-later
"""Approximate massing of the stepped, light roof. No interior or named use."""


def court(block, lod):
    def wing(x, y, w, d, h, tile, count):
        levels = 2 if h < 8 else 3
        strip = 7 if levels == 2 else 6
        for index in range(count):
            block(
                "Bays",
                [4, 2, strip, 3, strip, 3],
                x + w * ((index + 0.5) / count - 0.5),
                y,
                (h - 0.8) / 2,
                w / count,
                d,
                h + 0.8,
            )
        block("Deck", [3, tile, 2, 2, 2, 2], x, y, h + 0.08, w + 0.12, d + 0.12, 0.25)
        if lod < 3:
            for side in [-1, 1]:
                block(
                    "Capping", 3, x, y + side * (d / 2 - 0.08), h + 0.37, w, 0.21, 0.41
                )
                block(
                    "Capping",
                    3,
                    x + side * (w / 2 - 0.07),
                    y,
                    h + 0.37,
                    0.2,
                    d - 0.33,
                    0.41,
                )
                if lod < 2:
                    block(
                        "Coping",
                        1,
                        x,
                        y + side * (d / 2 - 0.08),
                        h + 0.59,
                        w + 0.14,
                        0.32,
                        0.07,
                    )
                    block(
                        "Coping",
                        1,
                        x + side * (w / 2 - 0.07),
                        y,
                        h + 0.59,
                        0.28,
                        d - 0.27,
                        0.07,
                    )
                    for i in range(1, count):
                        block(
                            "Joint",
                            3,
                            x + w * (i / count - 0.5),
                            y + side * d / 2,
                            h / 2,
                            0.17,
                            0.24,
                            h + 0.03,
                        )
                    for band in range(1, levels):
                        block(
                            "Belt",
                            2,
                            x,
                            y + side * d / 2,
                            (h + 0.8) * band / levels - 0.8,
                            w - 0.12,
                            0.17,
                            0.15,
                        )
                    if not lod:
                        for i in range(count * 5):
                            for floor in range(levels):
                                block(
                                    "Sill",
                                    2,
                                    x + w * ((i + 0.5) / (count * 5) - 0.5),
                                    y + side * (d / 2 + 0.04),
                                    (h + 0.8) * (floor + 0.27) / levels - 0.8,
                                    w / (count * 5) * 0.71,
                                    0.25,
                                    0.08,
                                )

    # A white upper deck, two lower returns and a darker stepped apron.
    wing(4.5, 5, 61, 44, 9.75, 8, 4)
    wing(19, 31, 32, 8, 9.72, 8, 2)
    wing(-30.5, 2.5, 9, 39, 7.2, 8, 1)
    wing(0, -26, 70, 18, 5.95, 9, 5)
    block("Ridge", 2, 6, -26, 6.22, 0.5, 18, 0.24)
    block("Link", 2, -10, -26, 6.25, 1.2, 18, 0.29)
    block("Entry", 5, -10, -35.08, 1.51, 4.9, 0.43, 3.4)
    block("Canopy", 3, -10, -36.1, 3.25, 7.5, 2.63, 0.28)
    for x, y, w, d in [(-6, 3, 4, 21), (22, 19, 7, 5), (23, -12, 6, 3)]:
        block("Hood", [1, 2, 1, 1, 1, 1], x, y, 10.425, w, d, 1.18)
        if lod < 3:
            block("HoodCap", 2, x, y, 10.94, w + 0.38, d + 0.38, 0.18)
            if lod < 2:
                for side in (-1, 1):
                    block(
                        "Reveal", 5, x + side * w / 2, y, 10.48, 0.085, d - 0.38, 0.52
                    )
                    if not lod:
                        for i in range(int(d)):
                            block(
                                "Fin",
                                3,
                                x + side * (w / 2 + 0.043),
                                y + i - (d - 1) / 2,
                                10.49,
                                0.14,
                                0.085,
                                0.68,
                            )
    if lod < 3:
        for side in (-1, 1):
            block("Column", 2, -10 + side * 3.23, -36.96, 1.43, 0.35, 0.35, 3.6)
            for index in range(6):
                block(
                    "SideBand",
                    5,
                    side * (35 + 0.023),
                    -12 + index * 5.37,
                    4.05,
                    0.13,
                    3.12,
                    1.34,
                )
        if lod < 2:
            for side in (-1, 1):
                for index in range(6):
                    for z in (3.33, 4.76):
                        block(
                            "SideFrame",
                            2,
                            side * 35.09,
                            -12 + index * 5.37,
                            z,
                            0.24,
                            3.29,
                            0.12,
                        )
            for i in range(5):
                block(
                    "DoorFrame", 1, -12.37 + i * 1.185, -35.31, 1.54, 0.075, 0.11, 3.16
                )
            if not lod:
                for i in range(1, 12):
                    block("DeckStrip", 3, -26 + i * 5, 5, 9.963, 0.088, 43.32, 0.038)
