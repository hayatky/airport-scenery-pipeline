"""RJNW passenger bridge in metres. Swivel at ground zero, cabin along +Y."""

import sys
from itertools import pairwise
from math import cos, radians, sin, sqrt, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.RJNW.scenery._common import pbr, workflow
from airports.RJNW.scenery._common.atlas import Atlas, trims

ATLAS = {"Opaque": trims(), "Glass": Atlas(512)}
ATLAS["Glass"].cell("glass", (0, 0, 512, 512), stretch=True)
ROLES = {k + "Glass": "Glass" for k in ["Inner", "Middle", "Outer", "Cab"]}
EDIT_CELL = "Opaque", "metal"
SAMPLES = 8


# The opaque sheet reserves its glass cell for the XP single-texture export.
def generate(folder, prefix, atlas):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    pbr.generate(folder, prefix, atlas)
    colors = {
        "paint": (220, 225, 228),
        "band": (42, 86, 77),
        "metal": (188, 196, 200),
        "roof": (202, 210, 214),
        "wood": (32, 36, 40),
        "tile": (69, 74, 78),
        "stone": (240, 34, 18),
        "glass": (72, 144, 117),
        "louver": (33, 36, 39),
    }
    for channel in ("BaseColor", "Roughness", "Metallic", "Normal", "Emissive", "AO"):
        path = folder / f"{prefix}_{channel}.png"
        im = Image.open(path).copy()
        for k, rect in atlas.cells.items():
            a = np.array(im.crop(rect), dtype=float)
            y, x = np.indices(a.shape[:2])
            if channel == "BaseColor" and k in colors:
                grain = a[:, :, 0] - a[:, :, 0].mean()
                if k == "glass":
                    grain = 10 - 20 * y / a.shape[0]
                    a[:, :, 3] = 52
                if k in ("tile", "wood"):
                    grain = 6 * np.sin(x * 0.64) + grain * 0.15
                a[:, :, :3] = colors[k] + grain[:, :, None]
                if k == "louver":
                    a[(x + y) % 150 < 75, :3] = (250, 179, 24)
            if k in ("tile", "wood", "glass", "louver", "stone"):
                if channel == "Normal":
                    a[:] = (128, 128, 255)
                    if k in ("tile", "wood"):
                        a[:, :, 0] += 20 * np.cos(x * 0.64)
                elif channel == "Metallic":
                    a[:] = 0
                elif channel == "AO":
                    a[:] = 255
                elif channel == "Roughness":
                    a[:] = 44 if k == "glass" else 172
                elif channel == "Emissive":
                    a[:] = (245, 16, 4) if k == "stone" else (0, 0, 0)
            if channel == "Emissive" and k == "glass":
                # Warm indirect light reflected along the inside of the glazing.
                a[:] = (0.43 + 0.57 * np.exp(-y / 110.0))[:, :, None] * np.array(
                    [124, 107, 82]
                )
            if channel == "Emissive" and k == "lamp":
                a[:] = (255, 235, 201)
            patch = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
            if k == "wall" and channel == "BaseColor":
                d = ImageDraw.Draw(patch)
                d.rectangle((0, 0, *patch.size), fill=(235, 238, 242, 255))
                d.text(
                    (patch.width / 2, patch.height / 2),
                    "ShinMaywa",
                    font=ImageFont.load_default(size=121),
                    anchor="mm",
                    fill=(0, 67, 164, 255),
                )
                # Match the wide, shallow physical face of the plate.
                patch = patch.crop((0, 181, patch.width, 331)).resize(
                    patch.size, Image.Resampling.LANCZOS
                )
            im.paste(patch, rect)
        im.save(path)


ATLAS["Opaque"].stretch.discard("band")
ATLAS["Opaque"].stretch.update(("wall", "louver"))


def sleeve(parts, lod, name, start, end, w, dz):
    p = parts[name + "Frame"]
    mid = (start + end) / 2
    length = end - start
    floor = 4 - dz
    top = 6.38 + dz
    if lod == 3:
        # At long range the roof is the top face of the closed sleeve.
        p.loft(
            [
                [(w, y, floor), (w, y, top + 0.13), (-w, y, top + 0.13), (-w, y, floor)]
                for y in (start, end)
            ],
            "band",
            sides={1: "paint"},
        )
        return
    p.box(0, mid, floor - 0.105, 2 * w, length, 0.105, "metal")
    p.box(0, mid, top, 2 * w, length, 0.1, "roof")
    parts[name + "Lining"].box(0, mid, floor, 2 * w - 0.12, length, 0.012, "tile")
    for s in (-1, 1):
        x = s * w
        parts[name + "Glass"].box(
            x, mid, floor + 0.08, 0.012, length, top - floor - 0.16, "glass"
        )
        for z in (floor - 0.11, top - 0.08):
            p.box(x, mid, z, 0.084, length, 0.19, "metal")
        for i in range(6):
            y = start + i * length / 5
            p.box(
                x, y, floor, 0.075, 0.065 if i in (0, 5) else 0.037, top - floor, "band"
            )
            if i < 5 and lod < 2:
                for j in (-1, 1):
                    u = x - s * (0.049 + 0.014 * j)
                    parts[name + "Truss"].beam(
                        (u, y, floor + 0.08),
                        (u, y + length / 5, top - 0.08),
                        0.027,
                        "band",
                        0.048,
                    )
                    if j == -1:
                        # Reverse the diagonal within this bay.
                        for v in parts[name + "Truss"].points[-8:]:
                            v.y = 2 * y + length / 5 - v.y
        if lod < 2:
            parts[name + "Lining"].box(
                s * 0.47, mid, top - 0.061, 0.15, length - 0.12, 0.058, "lamp"
            )
            parts[name + "Lining"].box(
                (w - 0.15) * s, mid, top - 0.28, 0.11, length - 0.18, 0.19, "lamp"
            )
            if lod == 0:
                for i in range(6):
                    y = start + length * i / 5
                    p.beam(
                        (x, y, floor + 0.93),
                        (x - 0.09 * s, y, floor + 0.93),
                        0.039,
                        "metal",
                    )
                    for z in (floor + 0.17, top - 0.31):
                        p.box(x + 0.021 * s, y, z, 0.042, 0.1, 0.11, "metal")
                for y in (start, end):
                    p.box(x, y, floor - 0.106, 0.12, 0.112, top - floor + 0.21, "paint")
            p.box((w - 0.15) * s, mid, top - 0.09, 0.10, length - 0.16, 0.09, "paint")
            p.cylinder(
                (x - 0.09 * s, start, floor + 0.93),
                (x - 0.09 * s, end, floor + 0.93),
                0.026,
                "metal",
                10,
            )
        if lod == 0:
            for z in (floor + 0.11, top - 0.13):
                p.box(x, mid, z, 0.042, length, 0.032, "band")
            for i in range(11):
                y = start + i * length / 10
                p.drum(x + 0.042 * s, y, top + 0.08, 0.02, 0.04, "metal", 8)
    if lod == 0:
        for i in range(15):
            p.box(
                0,
                start + (i + 0.5) * length / 15,
                top + 0.1,
                w * 2,
                0.055,
                0.04,
                "paint",
            )
    if name == "Outer" and lod < 2:
        for s in (-1, 1):
            # A narrow maker plate. Only the outward face gets the lettering.
            sign = parts["OuterBadge"]
            sign.box(
                s * (w + 0.055), mid - 1.34, floor + 0.18, 0.021, 1.45, 0.32, "paint"
            )
            sign.keys[-3 if s == 1 else -1] = "wall"


def drum(part, z, radius, height, key, n):
    """Unroll the whole circumference at constant scale with one axial seam."""
    start, face = len(part.points), len(part.faces)
    part.drum(0, 0, z, radius, height, key, n)
    step = 2 * radius * sin(tau / (2 * n))
    # The seam vertices are shared in geometry. Give the closing face its
    # own copy of the chart, including the same bounds for Atlas.project.
    for lo, hi in ((0, n - 1), (n - 1, n)):
        chart = {
            start + row * n + j % n: (step * j, row * height)
            for row in range(2)
            for j in range(lo, hi + 1)
        }
        chart[-1] = (0, 0)
        chart[-2] = (step * n, height)
        for i in range(lo, hi):
            part.charts[face + 2 + i] = chart


def skirt(part, radius, lo, hi, segments):
    """Circular wall with a continuous UV chart on each curved face."""
    first, start = len(part.faces), len(part.points)
    step = radians(hi - lo) / segments
    part.loft(
        [
            [
                (r * sin(a), r * cos(a), z)
                for r, z in (
                    (radius, 4),
                    (radius + 0.07, 4),
                    (radius + 0.07, 6.51),
                    (radius, 6.51),
                )
            ]
            for a in (radians(lo) + step * i for i in range(segments + 1))
        ],
        "paint",
    )
    for side, r in ((1, radius + 0.07), (3, radius)):
        chart = {
            start + 4 * i + j: (2 * r * sin(step / 2) * i, 2.51 * (j >= 2))
            for i in range(segments + 1)
            for j in (side, (side + 1) % 4)
        }
        for i in range(segments):
            part.charts[first + 2 + 4 * i + side] = chart


def draw(parts, lod):
    n = [40, 20, 12, 6][lod]
    drum(parts["Foundation"], -0.8, 0.81, 4.63, "concrete", n)
    fixed = parts["Vestibule"]
    rotor = parts["Rotunda"]
    ring = [64, 32, 16, 8][lod]
    drum(fixed, 3.79, 2.78, 0.21, "metal", ring)
    drum(fixed, 6.51, 2.82, 0.19, "paint", ring)
    # The two piers approach from -133.93 and +179.27 degrees in bridge space.
    # Keep their shared aperture clear of both the fixed jambs and swept cheeks.
    # A sliding intermediate panel divides the angular travel between the
    # fixed pier jamb and the rotating tunnel without sweeping either doorway.
    skirt(fixed, 2.69, -110, -85, [6, 3, 2, 1][lod])
    skirt(parts["Curtain"], 2.59, -85, -55, [7, 4, 2, 1][lod])
    skirt(fixed, 2.69, 87, 155, [16, 8, 4, 2][lod])
    skirt(rotor, 2.49, -55, -23, [7, 4, 2, 1][lod])
    skirt(rotor, 2.57, 23, 87, [15, 8, 4, 2][lod])
    if lod < 3:
        for z, rad, h in ((-0.05, 1, 0.21), (3.53, 1.05, 0.27), (6.69, 0.76, 0.06)):
            drum(fixed, z, rad, h, "metal", n)
        if lod < 2:
            for s in (-1, 1):
                fixed.box(s * 0.62, 0, 6.24, 0.16, 3.9, 0.08, "lamp")
            drum(fixed, 6.32, 2.75, 0.19, "paint", ring)
            for s in (-1, 1):
                fixed.box(s * 1.1, 0, 6.24, 0.16, 4.4, 0.08, "lamp")
            drum(fixed, 3.74, 2.79, 0.05, "metal", ring)
            for a in range(90, 132, 6):
                fixed.drum(
                    2.76 * sin(radians(a)),
                    2.76 * cos(radians(a)),
                    4,
                    0.017,
                    2.51,
                    "metal",
                    8,
                )
    for args in (
        ("Inner", 2.40, 9.11, 1.03, 0),
        ("Middle", 2.78, 9.53, 1.19, 0.17),
        ("Outer", 3.19, 10.54, 1.35, 0.34),
    ):
        sleeve(parts, lod, *args)
    cabin(parts, lod, n)
    chassis(parts, lod, n)
    stairs(parts, lod)


def cabin(parts, lod, n):
    c = parts["CabShell"]
    if lod == 3:
        c.box(0, 11, 3.76, 3.05, 2.55, 2.95, "paint")
        parts["Hood"].box(0, 12.63, 4, 2.49, 0.65, 2.53, "wood")
        return
    for z, h in ((3.76, 0.24), (6.46, 0.21)):
        c.drum(0, 11, z, 1.54, h, "paint", n)
        c.box(0, 11.67, z + 0.009, 2.82, 1.22, h - 0.018, "metal")
    for s in (-1, 1):
        x = s * 1.37
        c.box(x, 11, 4, 0.18, 2.57, 0.83, "paint")
        c.box(x, 11, 6.06, 0.18, 2.57, 0.4, "paint")
        for y in (9.85, 11.02, 12.16):
            c.box(x, y, 4.83, 0.175, 0.24, 1.23, "paint")
        parts["CabGlass"].box(x, 11.02, 4.83, 0.024, 2.24, 1.23, "glass")
        c.box(s * 1.22, 12.23, 4, 0.39, 0.2, 2.46, "metal")
        if lod < 2:
            c.box(s * 1.42, 11.01, 4, 0.11, 0.8, 2.21, "paint")
            c.box(s * 1.485, 11.01, 5, 0.024, 0.39, 0.77, "band")
            c.box(s * 1.51, 10.76, 4.92, 0.05, 0.13, 0.027, "metal")
            c.box(s * 0.67, 11.22, 6.34, 0.18, 1.94, 0.09, "lamp")
            c.box(s * 1.23, 11.02, 5.96, 0.06, 2.22, 0.1, "lamp")
            c.box(s * 0.91, 11.54, 4, 0.4, 0.46, 0.94, "band")
            c.box(s * 0.91, 11.54, 4.94, 0.45, 0.52, 0.06, "metal")
            c.box(s * 0.91, 11.69, 5, 0.29, 0.05, 0.19, "band")
            c.box(s * 0.91, 11.66, 5.02, 0.25, 0.015, 0.15, "band")
            for i in range(4):
                c.drum(
                    s * 0.91 + (i - 1.5) * 0.065,
                    11.46,
                    5,
                    0.021,
                    0.02,
                    "stone" if i == 0 else "band",
                    8,
                )
    if lod < 2:
        c.box(0, 11.24, 3.18, 1.56, 1.05, 0.58, "paint")
        for side in (-1, 1):
            c.box(side * 0.782, 11.24, 3.24, 0.02, 0.91, 0.43, "wood")
            for j in range(7):
                c.box(side * 0.8, 11.24, 3.26 + j * 0.06, 0.047, 0.91, 0.024, "metal")
        for i in range(7):
            c.box(-0.6 + i * 0.2, 11.32, 6.67, 0.105, 0.56, 0.036, "metal")
        for side in (-1, 1):
            for i in range(6):
                c.box(side * 1.47, 10.12 + i * 0.09, 4.09, 0.033, 0.03, 0.55, "metal")
            for z in (4.26, 5.86):
                c.box(side * 1.474, 11.34, z, 0.05, 0.1, 0.19, "metal")
    c.box(0, 12.6, 3.81, 2.45, 0.72, 0.19, "tile")
    c.box(0, 12.985, 3.77, 2.55, 0.13, 0.22, "wood")
    hood = parts["Hood"]
    folds = [14, 8, 3][lod]
    # Continuous U-shaped bellows around an open threshold.
    for side in (-1, 0, 1):
        spans = [0, 0.64, 1] if side else [-1, -0.42, 0, 0.42, 1]
        for lo, hi in pairwise(spans):
            rings = []
            for i in range(2 * folds + 1):
                t = i / (2 * folds)
                d = 0.115 * (i % 2)
                rings.append(
                    [
                        (
                            side * (1.11 + d + b) if side else a * 1.21,
                            12.31 + t * (0.38 + 0.29 * a) if side else 12.31 + 0.67 * t,
                            4 + 2.39 * a if side else 6.35 + d + b,
                        )
                        for a, b in ((lo, 0), (hi, 0), (hi, 0.055), (lo, 0.055))
                    ]
                )
            hood.loft(rings, "wood")
    if lod < 2:
        c.drum(0, 11.4, 6.67, 0.135, 0.105, "band", n)
        parts["CabBeacon"].drum(0, 11.4, 6.775, 0.079, 0.155, "stone", n)
        for x in (-0.93, 0.93):
            for i in range(12):

                def point(j, x=x):
                    return (x, 10.1 + j * 0.11, 3.79 - 0.63 * sin(j * tau / 24))

                c.beam(point(i), point(i + 1), 0.043, "wood")


def chassis(parts, lod, n):
    lift = parts["OuterLift"]
    bogie = parts["Bogie"]
    parts["Pistons"].box(0, 8, 1.06, 3.18, 0.46, 0.15, "metal")
    bogie.box(0, 8, 0.83, 3.16, 0.42, 0.35, "paint")
    for s, label in ((-1, "Left"), (1, "Right")):
        x = s * 1.49
        lift.box(
            x,
            8,
            1.7 if lod < 3 else 1.0,
            0.24,
            0.39,
            5.36 if lod < 3 else 6.06,
            "paint",
        )
        wheel = parts["Wheel" + label]
        wheel.cylinder((s * 0.82, 8, 0.4), (s * 1.18, 8, 0.4), 0.4, "wood", n)
        if lod == 3:
            continue
        parts["Pistons"].box(x, 8, 1, 0.154, 0.22, 3.05, "metal")
        bogie.box(s * 0.72, 8, 0.39, 0.14, 0.27, 0.52, "metal")
        wheel.cylinder((s * 1.18, 8, 0.4), (s * 1.23, 8, 0.4), 0.252, "metal", n)
        wheel.cylinder((s * 1.23, 8, 0.4), (s * 1.26, 8, 0.4), 0.14, "band", n)
        bogie.box(s * 0.99, 8, 0.87, 0.67, 0.45, 0.24, "louver")
        lift.box(x, 8, 6.77, 0.31, 0.47, 0.24, "metal")
        if lod < 2:
            lift.drum(x, 8, 7.06, 0.115, 0.045, "band", 16)
            lift.drum(x, 8, 7.105, 0.081, 0.067, "metal", 6)
            lift.beam((x, 8, 2.16), (x, 6.52, 3.62), 0.096, "metal")
            lift.box(x, 8, 1.75, 0.275, 0.42, 0.15, "band")
            for y in (7.82, 8.18):
                lift.drum(x + 0.13 * s, y, 1.84, 0.027, 4.98, "metal", 8)
            for i in range(8):
                y, z = 8 + 0.19 * sin(i * tau / 8), 0.4 + 0.19 * cos(i * tau / 8)
                wheel.cylinder((s * 1.23, y, z), (s * 1.26, y, z), 0.021, "paint", 8)
            bogie.drum(s * 1.28, 8, 1.18, 0.075, 0.1, "stone", 10)
    if lod < 3:
        lift.box(0, 8, 3.35, 3, 0.39, 0.23, "paint")
        bogie.cylinder((-1, 8, 0.4), (1, 8, 0.4), 0.12, "band", n)


STAIR_RUN = sqrt(7**2 - 3.8**2)


def stairs(parts, lod):
    if lod == 3:
        return
    p = parts["StairFlight"]
    landing = parts["OuterLanding"]
    landing.box(1.94, 9.91, 3.84, 1.22, 1.16, 0.16, "metal")
    for x in (1.68, 2.5):
        p.beam((x, 9.35, 3.91), (x, 9.35 - STAIR_RUN, 0.11), 0.068, "metal", 0.14)
        for h in (0.55, 1.02):
            p.beam((x, 9.35, 4 + h), (x, 9.35 - STAIR_RUN, 0.2 + h), 0.036, "paint")
        for i in range(6):
            p.box(
                x,
                9.35 - STAIR_RUN * i / 5,
                3.9 - 3.8 * i / 5,
                0.038,
                0.038,
                1.14,
                "metal",
            )
        if lod < 2:
            landing.box(x, 10.43, 4, 0.05, 0.05, 1.04, "metal")
            if x > 2:
                landing.box(2.09, 10.43, 5, 0.9, 0.05, 0.05, "paint")
            parts["StairCaster"].cylinder(
                (x - 0.05, 9.35 - STAIR_RUN, 0.11),
                (x + 0.05, 9.35 - STAIR_RUN, 0.11),
                0.11,
                "wood",
                12,
            )
    for i in range(1, 21):
        y = 9.35 - STAIR_RUN * (i - 0.5) / 20
        z = 4 - 0.19 * i
        p.box(2.09, y, z - 0.046, 0.81, 0.28, 0.046, "metal")
        if lod == 0:
            p.box(2.09, y - 0.109, z, 0.8, 0.045, 0.008, "tile")
            for j in range(5):
                p.box(2.09, y - 0.07 + 0.04 * j, z, 0.79, 0.009, 0.007, "band")
    if lod < 2:
        landing.box(2.5, 9.88, 5, 0.05, 1.08, 0.05, "paint")


def edit_test(objects):
    for v in objects["Foundation"].data.vertices:
        v.co.x *= 1.08
        v.co.y *= 1.08
    for v in objects["CabBeacon"].data.vertices:
        v.co.y += 0.24
    return "Foundation", "CabBeacon"


if __name__ == "__main__":
    print(workflow.run(__file__, sys.argv[1]))
