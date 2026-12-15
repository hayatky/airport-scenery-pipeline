"""Noto cargo office and paired apron-facing loading doors."""

from airports.RJNW.scenery.rescue.support import (
    door,
    glazing,
    layouts,
    roof,
    unit,
)
from airports.RJNW.scenery.rescue.support import edit_test as edit_test
from airports.RJNW.scenery.rescue.support import generate as generate_base

ATLAS = layouts()
REVIEW_WIDTH = 1088
SAMPLES = 24
SIGN = "航空貨物"


def generate(folder, prefix, atlas):
    import numpy as np
    from PIL import Image

    generate_base(folder, prefix, atlas)
    if "wall" not in atlas.cells:
        return
    path = folder / f"{prefix}_Emissive.png"
    with Image.open(path) as src:
        image = src.copy()
    for key in ("wall", "band", "paint"):
        rect = atlas.cells[key]
        y, x = np.indices((rect[3] - rect[1], rect[2] - rect[0]))
        if key == "wall":
            # Warehouse face at 40 px/m, two pools below the loading lights.
            u, z = (x - atlas.pad) / 40, (y.max() - atlas.pad - y) / 40
            wash = sum(
                np.exp(-(((u - c) / 2.6) ** 2) - ((z - 3.9) / 2.1) ** 2)
                for c in (3.75, 11.25)
            )
        else:
            wash = np.exp(
                -(((x / x.max() - 0.5) / 0.42) ** 2) - ((y / y.max() - 0.65) / 0.5) ** 2
            )
        image.paste(
            Image.fromarray(((0.15 + wash[..., None]) * [49, 37, 24]).astype("uint8")),
            rect,
        )
    image.save(path)


def vestibule(p, lod):
    p["Threshold"].box(-3.95, -6.98, -0.8, 4.65, 1.65, 0.90, "concrete")
    p["EntranceHood"].box(-3.95, -6.99, 3.02, 4.85, 1.72, 0.26, "paint")
    if lod >= 2:
        p["Entrance"].box(-3.95, -6.97, 0.10, 4.40, 1.54, 2.92, "blue")
    else:
        p["Glass"].box(-3.95, -7.71, 0.10, 4.4, 0.018, 2.92, "glass")
        for side in (-1, 1):
            x = -3.95 + side * 2.2
            p["Glass"].box(x, -6.95, 0.10, 0.018, 1.50, 2.92, "glass")
            for y in (-6.2, -6.95, -7.71):
                p["EntryFrames"].box(x, y, 0.10, 0.13, 0.13, 2.92, "paint")
            for z in (0.10, 2.43, 2.94):
                p["EntryFrames"].box(x, -6.95, z, 0.12, 1.5, 0.08, "paint")
            p["Handles"].box(
                -3.95 + 0.17 * side, -7.82, 1.02, 0.045, 0.16, 0.52, "metal"
            )
    for dx in (-2.2, 2.2) if lod >= 2 else (-1.1, 0, 1.1):
        p["EntryFrames"].box(-3.95 + dx, -7.71, 0.10, 0.105, 0.15, 2.92, "paint")
    for z in (0.10, 2.43):
        p["DoorRail"].box(-3.95, -7.73, z, 4.4, 0.13, 0.10, "paint")
    if lod < 3:
        p["EntryLight"].box(-3.95, -7.36, 2.94, 2.4, 0.2, 0.08, "lamp")


def draw(p, lod):
    p["Foundation"].box(0, 1.25, -0.8, 28.1, 15.1, 0.88, "concrete")
    for x, width in ((-10.12, 7.76), (6.12, 15.76)):
        p["Base"].box(x, 1.25, 0.08, width, 14.98, 0.22, "plinth")
    roof(p, lod, 28.5, 18, 5.44)
    p["Fascia"].box(0, -8.83, 4.22, 28.5, 0.34, 0.84, "paint")
    p["Canopy"].box(0, -7.43, 4.22, 28.36, 2.46, 0.84, "paint")
    vestibule(p, lod)
    if lod == 3:
        p["Envelope"].box(0, 1.25, 0.08, 27.8, 14.9, 4.98, "wall")
        p["OfficeGlass"].box(-10.2, -6.23, 0.93, 6, 0.09, 2.09, "blue")
        for x in (2.48, 10):
            p["Shutters"].box(x, -6.24, 0.12, 6.18, 0.1, 3.68, "shutter")
        return
    p["Warehouse"].box(6.4, 1.25, 0.08, 15, 14.9, 4.98, "wall")
    p["Office"].box(-7.5, 2.86, 0.08, 12.8, 11.68, 4.98, "wall", front="glow")
    p["Spandrel"].box(-7.5, -4.59, 3.02, 12.8, 3.22, 2.04, "wall")
    for x, w in [(-13.55, 0.7), (-6.65, 1.1), (-1.45, 0.7)]:
        p["Piers"].box(x, -4.59, 0.08, w, 3.22, 2.94, "wall")
    p["KneeWall"].box(-10.2, -6.07, 0.08, 6, 0.26, 0.85, "wall")
    glazing(p, lod, -10.2, -6.075, 0.93, 6, 2.09, 5)
    if lod < 2:
        for i, char in enumerate(SIGN):
            p["Letters"].extrude_text(
                char,
                (i - 1.5) * 1.55,
                -9.055,
                4.69,
                0.70,
                0.70,
                0.115,
                "letters",
                resolution=2,
            )
    for x in (2.48, 10):
        p["Shutters"].box(x, -6.24, 0.12, 6.18, 0.1, 3.68, "shutter")
        p["BottomRails"].box(x, -6.31, 0.08, 6.21, 0.1, 0.13, "metal")
    unit(p, lod, -8.4, 4, 5.44)
    door(p, lod, -10, 8.7)
    for x in (2.48, 10):
        if lod < 2:
            p["BackHoods"].box(x, 8.87, 3.8, 6.5, 0.45, 0.39, "band")
            for dx in (-3.16, 3.16):
                p["BackTracks"].box(x + dx, 8.81, 0.08, 0.15, 0.23, 3.72, "metal")
            p["BackRails"].box(x, 8.82, 0.09, 6.2, 0.13, 0.12, "metal")
        p["BackShutters"].box(x, 8.75, 0.1, 6.2, 0.12, 3.7, "band", back="shutter")
        for dx in (-3.18, 3.18):
            p["Tracks"].box(x + dx, -6.31, 0.08, 0.18, 0.3, 3.9, "metal")
        p["Hoods"].box(x, -6.47, 3.8, 6.56, 0.6, 0.39, "band")
        p["LoadingLights"].box(x, -8.8, 4.06, 2.1, 0.3, 0.16, "lamp")
        if lod < 2:
            for i in range(5):
                u = x + (i - 2) * 1.1
                p["VisionFrames"].box(u, -6.32, 1.65, 0.85, 0.07, 0.32, "metal")
                p["VisionSlots"].box(u, -6.364, 1.69, 0.76, 0.025, 0.24, "window")
    p["Counter"].box(-10.2, -4.7, 0.08, 5.9, 0.73, 1, "band")
    for x in (-10, -4):
        p["OfficeLights"].box(x, -4.55, 2.89, 3.2, 0.42, 0.13, "lamp")
        u = -7.35 if x == -10 else -3.35
        p["RearWindows"].box(u, 8.74, 1.1, 3.3, 0.12, 1.65, "window")
        if lod < 2:
            for dx in (-1.65, -0.55, 0.55, 1.65):
                p["RearFrames"].box(u + dx, 8.81, 1.1, 0.072, 0.13, 1.65, "metal")
            for z in (1.02, 2.75):
                p["RearFrames"].box(u, 8.81, z, 3.46, 0.22, 0.08, "paint")
    if lod < 2:
        for i in range(15):
            x = -13.65 + i * 1.95
            p["Outriggers"].box(x, -7.43, 4.01, 0.105, 2.46, 0.21, "metal")
            if not lod:
                p["Flanges"].box(x, -7.43, 3.98, 0.185, 2.46, 0.03, "paint")
        for s in (-1, 1):
            p["Drainpipes"].drum(s * 13.99, 7.9, 0.02, 0.089, 5.14, "metal", 10)
            p["EdgeTrim"].box(
                0, -8.96, 4.21 if s < 0 else 5.38, 28.54, 0.14, 0.065, "metal"
            )
        for x in (-12, -10, -8):
            p["Cabinets"].box(x, -3.34, 0.08, 1.7, 0.64, 1.93, "paint")
            for z in (0.61, 1.21, 1.81):
                p["Pulls"].box(x, -3.69, z, 0.35, 0.08, 0.045, "metal")
            p["Terminals"].box(x, -4.7, 1.08, 0.075, 0.07, 0.27, "metal")
            p["Terminals"].box(x, -4.7, 1.28, 0.72, 0.09, 0.42, "dark")
        for y in (-3, 1, 5):
            p["SideVents"].box(13.96, y, 3, 0.15, 1.95, 0.7, "louver")
        for x in (-12, -8, -4):
            p["PorchLights"].box(x, -8.8, 4.06, 1.28, 0.3, 0.16, "lamp")
        if not lod:
            for i in range(25):
                if abs(i - 12) < 3:
                    continue
                p["FasciaJoints"].box(
                    (i - 12) * 1.12, -9.008, 4.23, 0.024, 0.018, 0.83, "metal"
                )
