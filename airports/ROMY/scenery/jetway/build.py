# SPDX-License-Identifier: GPL-3.0-or-later
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
sys.path.insert(0, str(HERE))
from airports.ROMY.scenery.jetway.geometry import SIDES, build  # noqa: E402

SPEC = json.loads((HERE / "spec.json").read_text())["design"]


def draw(p, lod):
    hub = SPEC["fixed_m"]
    cab = SPEC["cab_y_m"]
    far = lod == 3
    deck = p["Fixed"]
    deck.box(0, 9, 4.555, 3.28, 18, 0.51)
    deck.box(0, 9, 7.785, 3.48, 18, 0.35, "roof")
    for s in SIDES:
        p["Windows" if far else "Glass"].box(
            s * 1.46, 9, 5.065, 0.04, 18, 2.72, "night" if far else "glass"
        )
        if not far:
            for z in (5.04, 7.37):
                deck.box(s * 1.58, 9, z, 0.17, 18, 0.47, "band")
        if lod < 2:
            for i in range(7):
                y = i * 2.5
                if not lod or i % 2 == 0:
                    p["Jambs"].box(s * 1.59, y + 0.1, 5.45, 0.14, 0.14, 2.04, "roof")
                for k in SIDES if lod == 0 else [(-1) ** i]:
                    p["Truss"].beam(
                        (s * (1.65 + k * 0.056), y, 6.44 - k * 1.02),
                        (s * (1.65 + k * 0.056), y + 2.5, 6.44 + k * 1.02),
                        0.14,
                        "roof",
                    )
            p["Signs"].box(s * 1.69, 9, 4.45, 0.08, 2.35, 0.56, "sign")
    if lod < 2:
        for y in (2, 5, 8, 11, 14, 16) if not lod else (4, 12):
            for side in SIDES:
                p["Lighting"].box(side * 1.37, y, 7.17, 0.16, 1.48, 0.14, "lamp")
    pivot = p["Rotunda"]
    if lod >= 2:
        pivot.box(0, hub, -0.8, 1.8, 1.8, 5.36, "band")
        pivot.box(0, hub, 4.53, 4, 3.98, 3.79)
    else:
        n = 16 if lod == 0 else 8
        for z, r, h, key in [
            (-0.8, 1.21, 1.03, "frame"),
            (0.23, 0.86, 3.84, "wall"),
            (4.07, 1.36, 0.48, "frame"),
            (4.55, 2.16, 0.52, "band"),
            (5.07, 2.01, 2.78, "wall"),
            (7.85, 2.17, 0.47, "roof"),
        ]:
            pivot.drum(0, hub, z, r, h, key, n)
        p["VentEast"].drum(0, hub, 8.32, 0.24, 0.23, "red", 8)
    # Level bearing to sloping nested sleeves, with stepped outer sections.
    count = 1 if far else 3
    for i in range(count):
        y = 19 + i * 16 / count
        z = 5.07 - i * 1.49 / count
        w = 2.65 + 0.18 * i
        h = 2.45 + 0.11 * i
        part = p[f"Sleeve{i + 1}"]
        part.beam(
            (0, y, z + 1.18), (0, y + 16 / count, z + 1.18 - 1.49 / count), w, "rib"
        )
        if lod < 2:
            for s in SIDES:
                for dz in (0.02, h - 0.09):
                    part.beam(
                        (s * w / 2, y, z + dz),
                        (s * w / 2, y + 16 / count, z + dz - 1.49 / count),
                        0.12,
                        "frame",
                    )
                part.box(s * w / 2, y + 0.14, z - 0.15, 0.16, 0.23, h + 0.25, "band")
    wagon = p["Bogie"]
    if far:
        wagon.box(0, 33, -0.8, 3.34, 0.88, 4.5, "frame")
    else:
        wagon.box(0, 33, 0.42, 3.73, 0.62, 0.54, "stripe")
        wagon.box(0, 33, 3.24, 3.76, 0.85, 0.34, "frame")
        for s in SIDES:
            x = s * 1.54
            wagon.box(x, 33, -0.8, 0.41, 0.65, 0.92, "rubber")
            wagon.box(x, 33, 0.83, 0.36, 0.4, 2.48, "band")
            if lod == 0:
                wagon.drum(x, 33, 0.96, 0.25, 1.12, "frame", 8)
            for k in SIDES:
                if lod < 2:
                    wagon.drum(
                        x - 0.25,
                        33 + k * 0.47,
                        0.5,
                        0.5,
                        0.5,
                        "rubber",
                        12 if not lod else 8,
                        True,
                    )
                    if not lod:
                        wagon.drum(
                            x - 0.27, 33 + k * 0.47, 0.5, 0.27, 0.54, "roof", 8, True
                        )
                else:
                    wagon.box(x, 33 + k * 0.47, 0, 0.54, 0.9, 0.94, "rubber")
    head = p["Cab"]
    if lod < 2:
        for z, r, h, key in [
            (3.23, 1.92, 0.41, "frame"),
            (3.64, 1.77, 2.64, "wall"),
            (6.28, 1.94, 0.27, "roof"),
        ]:
            head.drum(0, cab, z, r, h, key, 12 if not lod else 8)
        head.box(0, cab + 1.77, 4.76, 1.8, 0.12, 1.02, "office")
        head.box(0, cab + 1.81, 5.95, 1.19, 0.11, 0.18, "lamp")
    else:
        head.box(0, cab, 3.23, 3.76, 3.72, 3.32)
    folds = p["Bellows"]
    if lod:
        folds.box(-2.08, cab, 3.52, 1.67, 2.44, 2.81, "rubber")
    else:
        folds.box(-1.76, cab, 3.55, 0.13, 2.37, 2.71, "rubber")
        folds.box(-2.33, cab, 3.48, 1.35, 2.49, 0.17, "band")
        for i in range(8):
            x = -1.84 - 0.15 * i
            reach = 1.16 + 0.073 * (i % 2)
            for side in SIDES:
                folds.box(x, cab + side * reach, 3.59, 0.158, 0.18, 2.58, "rubber")
            folds.box(
                x, cab, 6.15, 0.158, 2 * reach + 0.18, 0.14 + 0.07 * (i % 2), "rubber"
            )
        for y in (31.9, 33.15):
            p["Climate"].box(0, y, 6.32, 1.22, 1.13, 0.64, "roof", "vent")
            p["Climate"].drum(0, y, 6.96, 0.41, 0.06, "frame", 10)
        p["Lighting"].box(-2.58, cab, 6.095, 0.13, 1.02, 0.06, "lamp")
        stairs = p["ServiceStair"]
        stairs.box(2.14, 34, 3.43, 1.4, 2.55, 0.19, "band")
        for s in SIDES:
            for z in (0, 1):
                stairs.beam(
                    (2.14 + s * 0.53, 27, 0.1 + z),
                    (2.14 + s * 0.53, 32.8, 3.57 + z),
                    0.09,
                    "frame",
                )
            for i in range(5):
                stairs.box(
                    2.14 + s * 0.53,
                    27 + i * 1.45,
                    0.1 + 0.8675 * i,
                    0.07,
                    0.07,
                    1,
                    "roof",
                )
        for i in range(18):
            stairs.box(2.14, 27 + i * 0.322, 0.1 + i * 0.193, 1.08, 0.34, 0.08, "roof")


if __name__ == "__main__":
    build(HERE, draw)
