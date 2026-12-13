# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared fittings for the three support buildings."""

from airports.ROMY.scenery.jetway.geometry import SIDES


def window(p, lod, x, y, z, w, h, side, short=False):
    def add(part, u, t, b, width, depth, height, key):
        if short:
            p[part].box(x + side * t, y + u, b, depth, width, height, key)
        else:
            p[part].box(x + u, y + side * t, b, width, depth, height, key)

    add("Windows", 0, 0.04, z, w, 0.095, h, "office")
    if lod < 3:
        add("Glass", 0, 0.105, z + 0.035, w - 0.07, 0.032, h - 0.07, "glass")
    if lod == 0:
        for k in SIDES:
            add(
                "Sills",
                0,
                0.108,
                z + (h if k > 0 else 0),
                w + 0.18,
                0.21,
                0.08,
                "frame",
            )
            add("Mullions", k * w / 6, 0.127, z, 0.052, 0.06, h, "roof")


def plant(p, lod, x, y, z):
    unit = p["VentEast"]
    unit.box(x, y, z, 2.2, 1.65, 1.1, "frame", "vent", "vent")
    if not lod:
        for k in SIDES:
            unit.drum(x + 0.53 * k, y, z + 1.1, 0.44, 0.056, "rubber", 12)
            for i in range(-2, 3):
                unit.box(
                    x + 0.53 * k,
                    y + i * 0.14,
                    z + 1.156,
                    0.84 - 0.08 * abs(i),
                    0.04,
                    0.035,
                    "wall",
                )


def slope(part, side, start, end, high, low, length, thickness, key, along_x=False):
    pts = []
    for dz in (-thickness, 0):
        for v, h in [(start, high), (end, low)]:
            for s in SIDES:
                u = s * length / 2
                pts.append((side * v, u, h + dz) if along_x else (u, side * v, h + dz))
    part.solid(
        pts,
        [
            (f, key)
            for f in [
                (0, 1, 3, 2),
                (4, 5, 7, 6),
                (0, 1, 5, 4),
                (2, 3, 7, 6),
                (0, 2, 6, 4),
                (1, 3, 7, 5),
            ]
        ],
    )


def gable(part, width, depth, eave, ridge, base):
    pts = []
    for s in SIDES:
        for v, z in [
            (-width / 2, base),
            (width / 2, base),
            (width / 2, eave),
            (0, ridge),
            (-width / 2, eave),
        ]:
            pts.append((s * depth / 2, v, z))
    faces = [tuple(range(5)), tuple(range(5, 10))]
    faces.extend((i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5))
    part.solid(pts, [(f, "wall") for f in faces])
