"""Noto Satoyama Airport. +Y faces the parking lot. Dimensions in metres."""

from itertools import pairwise
from math import cos, pi, sin, sqrt

from airports.RJNW.scenery._common import coords
from airports.RJNW.scenery.terminal.maps import generate as generate
from airports.RJNW.scenery.terminal.maps import layouts

CENTER = coords.point("RJNW_Terminal")
ENDS = coords.pier_ends(CENTER)
ATLAS = layouts()
EDIT_CELL = ("Wall", "band")
ROLES = {}
REVIEW_WIDTH = 1280
SAMPLES = 7
SIGNS = (-1, 1)


def part(parts, name, role="Trim"):
    ROLES[name] = role
    return parts[name]


def ring(p, z, w, d, u, v, h, key):
    """Four independent strips around the central light well."""
    for s in SIGNS:
        p.box(0, s * (d + v) / 4, z, w, (d - v) / 2, h, key)
        p.box(s * (w + u) / 4, 0, z, (w - u) / 2, v, h, key)


def shell(p, lod):
    wall = part(p, "Spandrels", "Wall")
    stone = part(p, "Plinth", "Wall")
    roof = part(p, "StandingSeams", "Roof")
    glazing = part(p, "CurtainWall", "Glass")
    trim = part(p, "Reveals")
    stone.box(0, 0, -0.8, 71.8, 37.8, 0.88, "concrete")
    ring(roof, 17.21, 74.4, 40.5, 40, 12, 0.26, "roof")
    for s in SIGNS:
        roof.box(0, s * 20.49, 17.47, 75.1, 0.22, 0.14, "cap")
        roof.box(s * 37.43, 0, 17.47, 0.24, 40.76, 0.14, "cap")
    for i, (z, h) in enumerate(
        ((4.18, 0.87), (7.92, 1.84), (12.02, 1.83), (15.91, 1.56))
    ):
        w, d = (72.2, 38.1) if i == 0 else (75.1, 41.2)
        ring(wall, z, w, d, w - 0.7, d - 0.7, h, "band")
        if lod < 2:
            ring(trim, z - 0.064, w - 0.08, d - 0.08, w - 0.5, d - 0.5, 0.064, "frame")
            ring(
                trim,
                z + h - 0.04,
                w + 0.02,
                d + 0.02,
                w - 0.24,
                d - 0.24,
                0.052,
                "metal",
            )
        if i < 3:
            u, v = (40, 12) if i else (40, 15)
            ring(
                part(p, "FloorPlates", "Wall"),
                z + 0.06,
                w - 0.7,
                d - 0.7,
                u,
                v,
                h - 0.06,
                "floor",
            )
            if lod < 2:
                ring(
                    part(p, "Soffit"),
                    z - 0.01,
                    w - 0.74,
                    d - 0.74,
                    u,
                    v,
                    0.075,
                    "ceiling",
                )
    ring(part(p, "UpperSoffit"), 15.905, 74.4, 40.5, 40, 12, 1.305, "ceiling")
    for level, (z, h) in enumerate(
        ((0.08, 4.1), (5.05, 2.87), (9.76, 2.26), (13.85, 2.06))
    ):
        x, y = (35.5, 18.55) if level < 2 else (36.42, 19.48)
        for s in SIGNS:
            if level == 2 and s == -1:
                for j in SIGNS:
                    glazing.box(j * (x + 16) / 2, -y, z, x - 16, 0.076, h, "glass")
                    glazing.box(j * 16, -15.25, z, 0.08, 8.5, h, "glass")
                glazing.box(0, -11, z, 32, 0.076, h, "glass")
            else:
                glazing.box(0, s * y, z, x * 2, 0.076, h, "glass")
            glazing.box(s * x, 0, z, 0.076, y * 2, h, "glass")
            if lod < 2:
                mull = part(p, "WindowFrames")
                for k in range(-24, 25, 1 if not lod else 2):
                    xx = x * k / 24
                    yy = -11 if level == 2 and s < 0 and abs(xx) < 16 else s * y
                    frame = (
                        part(p, "EntranceMullion")
                        if not level and s == 1 and k == 0
                        else mull
                    )
                    frame.box(xx, yy, z, 0.086, 0.145, h, "metal")
                for k in range(-12, 13, 1 if not lod else 2):
                    mull.box(s * x, k * y / 13, z, 0.14, 0.085, h, "metal")
                if not lod:
                    for t in (0.10, h - 0.11):
                        if level != 2 or s > 0:
                            mull.box(0, s * y, z + t, 2 * x, 0.16, 0.069, "metal")
                        mull.box(s * x, 0, z + t, 0.16, 2 * y, 0.069, "metal")
            if level >= 2 or (level == 1 and s > 0):
                blinds = part(p, "OfficeBlinds")
                # Roller blinds are behind the glass. Leave the terrace opening clear.
                bays = 6 if lod == 2 else 12
                for k in range(-bays, bays):
                    a = x * (k + 0.5) / bays
                    if level == 2 and s < 0 and abs(a) < 16:
                        continue
                    drop = (0.36, 0.82, 0.92, 0.71, 0.93, 0.55, 0.87)[
                        (k + 3 * level + s) % 7
                    ] * h
                    blinds.box(
                        a,
                        s * (y - 0.72),
                        z + h - drop,
                        x / bays - 0.12,
                        0.055,
                        drop,
                        "blinds",
                    )
                if level >= 2:
                    blinds.box(
                        s * (x - 0.69),
                        0,
                        z + 0.48,
                        0.055,
                        2 * y - 1.46,
                        h - 0.48,
                        "blinds",
                    )
            if level > 0:
                part(p, "OfficeCore").box(
                    0,
                    s * (8 if level == 2 else 9),
                    z,
                    69,
                    0.2,
                    h,
                    "shade" if lod == 2 else "pillar",
                )
                for j in SIGNS:
                    trim.box(j * 31, s * 4.5, z, 0.18, 9, h, "shade")
    for s in SIGNS:
        for k in range(-5, 6):
            x = k * 7
            stone.box(x, s * 19.14, -0.8, 0.72, 0.82, 8.72, "granite")
            if lod == 0:
                trim.box(x, s * 19.14, 0.06, 0.81, 0.9, 0.19, "frame")
                trim.box(x, s * 19.14, 7.64, 0.93, 1.04, 0.28, "metal")
        for k in range(-2, 3):
            stone.box(s * 36, k * 6.4, -0.8, 0.8, 0.72, 8.72, "granite")
    if lod < 2:
        for x in (-24.5, -3.5, 17.5):
            entry = part(p, "SlidingDoors")
            for s in SIGNS:
                for yy in (18.61, 21.39):
                    entry.box(x + 2.57 * s, yy, 0.08, 0.18, 0.16, 2.86, "frame")
                entry.box(x + 2.54 * s, 20, 0.08, 0.13, 2.81, 0.19, "frame")
                entry.box(x + 2.54 * s, 20, 1.06, 0.13, 2.81, 0.075, "plant")
                glazing.box(x + s * 2.54, 20, 0.08, 0.08, 2.8, 2.83, "glass")
                entry.box(x + s * 1.95, 21.39, 0.08, 0.12, 0.14, 2.83, "metal")
                entry.box(x + s * 0.066, 21.39, 0.08, 0.08, 0.12, 2.83, "metal")
                entry.box(x + s * 1.29, 21.4, 1.06, 2.45, 0.135, 0.075, "plant")
            glazing.box(x, 21.36, 0.08, 5.1, 0.067, 2.83, "glass")
            entry.box(x, 20, 2.91, 5.65, 3.08, 0.38, "frame")
            entry.box(x, 21.55, 2.94, 3, 0.04, 0.31, "green")
            if not lod:
                part(p, "EntranceSigns").extrude_text(
                    "行政センター" if x < -20 else "ターミナルビル",
                    x,
                    21.587,
                    3.095,
                    2.36,
                    0.21,
                    0.032,
                    "lamp",
                    front=False,
                    resolution=1,
                )
            entry.box(x, 20, 2.86, 4, 0.21, 0.05, "lamp")
            stone.box(x, 20.22, -0.8, 5.75, 3.7, 0.88, "concrete")
    # Roller doors at ramp service level.
    for x in (-31.5, -24.5, 3.5, 10.5, 17.5, 24.5, 31.5):
        trim.box(x, -18.68, 0.08, 6.18, 0.18, 3.64, "shutter")
        trim.box(x, -18.85, 3.65, 6.38, 0.45, 0.38, "plant")
        if not lod:
            for j in range(5):
                trim.box(x + 1.04 * (j - 2), -18.79, 2.3, 0.83, 0.06, 0.29, "shade")


def vault(p, lod):
    if lod == 2:
        # An opaque convex section hides the light well when the interior drops out.
        section = [(-6, 17.2), (6, 17.2)] + [
            (7.5 * sin(i * 0.927295218 / 5), 12.98 + 7.5 * cos(i * 0.927295218 / 5))
            for i in range(5, -6, -1)
        ]
        part(p, "Skylight").loft(
            [[(x, y, z) for y, z in section] for x in (-20, 20)], "skylight"
        )
        ribs = part(p, "VaultRibs", "Roof")
        for x in range(-20, 21, 4):
            ribs.arch_vault(x, 0, 17.54, 0.18, 12.12, 3.04, 0.21, "cap", 6)
        return
    glass = part(p, "Skylight", "Glass")
    ribs = part(p, "VaultRibs", "Roof")
    n = (24, 12, 8)[lod]
    glass.arch_vault(0, 0, 17.48, 40, 12, 3, 0.063, n=n)

    def arc(i):
        return 6 * sin((2 * i / n - 1) * 0.927295218) * 1.25, 12.98 + 7.5 * cos(
            (2 * i / n - 1) * 0.927295218
        )

    for i in range(n + 1):
        y, z = arc(i)
        ribs.box(0, y, z - 0.035, 40.2, 0.095, 0.11, "cap")
    for x in range(-20, 21, (2, 4, 10)[lod]):
        ribs.arch_vault(x, 0, 17.54, 0.18, 12.12, 3.04, 0.24, "cap", n)
        if not lod and x % 10 == 0:
            steel = part(p, "VaultWeb")
            steel.arch_vault(x, 0, 17.03, 0.085, 11.97, 2.85, 0.095, "metal", n)
            for i in range(n):
                a, b = arc(i), arc(i + 1)
                steel.beam(
                    (x, a[0], a[1] - (0.19 if i % 2 else 0.61)),
                    (x, b[0], b[1] - (0.61 if i % 2 else 0.19)),
                    0.057,
                    "metal",
                )
    for s in SIGNS:
        profile = [(-6, 17.2), (6, 17.2)] + [arc(i) for i in range(n, -1, -1)]
        glass.loft(
            [[(x, y, z) for y, z in profile] for x in (19.9 * s, 20 * s)], "glass"
        )
        if lod < 2:
            for y in range(-5, 6):
                ribs.box(
                    20.02 * s, y, 17.4, 0.13, 0.076, sqrt(56.25 - y * y) - 4.42, "cap"
                )


def deck(p, lod):
    deck = part(p, "Lookout", "Wall")
    deck.box(0, -15.25, 9.76, 32, 8.5, 0.07, "tile")
    rail = part(p, "Windbreak")
    glass = part(p, "Windscreen", "Glass")
    for s in SIGNS:
        deck.box(16.13 * s, -16, 9.76, 0.67, 7.1, 2.26, "tile")

    def edge(x):
        # The plan shows a bowed terrace outside the straight band above it.
        return -19.96 - 1.97 * (1 - (x / 15.8) ** 2)

    xs = [1.58 * i for i in range(-10, 11, 1 if not lod else 2)]
    deck.loft(
        [
            [
                (x, y, z)
                for y, z in (
                    (-19.5, 9.39),
                    (edge(x) - 0.33, 9.39),
                    (edge(x) - 0.33, 9.83),
                    (-19.5, 9.83),
                )
            ]
            for x in xs
        ],
        "tile",
    )
    glass.loft(
        [
            [
                (x, edge(x) + dy, z)
                for dy, z in (
                    (0, 9.94),
                    (0, 10.98),
                    (0.52, 11.92),
                    (0.478, 11.92),
                    (-0.042, 10.98),
                    (-0.042, 9.94),
                )
            ]
            for x in xs
        ],
        "glass",
    )
    for x in xs:
        y = edge(x)
        rail.beam((x, y, 9.86), (x, y, 10.98), 0.108, "metal")
        rail.beam((x, y, 10.98), (x, y + 0.50, 11.93), 0.108, "metal")
        rail.beam((x, y + 0.50, 11.93), (x, -19.36, 12.23), 0.095, "metal")
        if not lod:
            rail.box(x, y + 0.06, 9.83, 0.25, 0.44, 0.24, "frame")
            rail.beam((x, y, 10.87), (x, y + 0.22, 10.87), 0.062, "metal")
    for a, b in pairwise(xs):
        for z, dy in ((10.49, 0.17), (10.87, 0.17), (11.92, 0.50)):
            rail.beam((a, edge(a) + dy, z), (b, edge(b) + dy, z), 0.076, "metal")
    if lod:
        return
    for x in range(-14, 15, 7):
        deck.box(x, -11.58, 9.83, 0.91, 1.21, 2.18, "tile")
    for x in (-9, 5):
        base = edge(x) + 1.12
        deck.box(x, base, 9.83, 0.84, 0.84, 0.17, "concrete")
        deck.box(x, base + 0.72, 9.83, 0.86, 0.55, 0.28, "concrete")
        deck.box(x, base + 0.72, 10.11, 0.87, 0.56, 0.025, "tile")
        scope = part(p, "Binoculars")
        first = len(scope.points)
        scope.drum(x, -18.75, 10.0, 0.28, 0.06)
        scope.drum(x, -18.75, 10.06, 0.081, 0.99)
        scope.box(x, -18.75, 10.94, 0.31, 0.28, 0.34, "plant")
        scope.cylinder(
            (x - 0.23, -18.75, 11.21), (x + 0.23, -18.75, 11.21), 0.065, "frame"
        )
        for s in SIGNS:
            a = x + s * 0.125
            scope.cylinder((a, -19.07, 11.34), (a, -18.54, 11.2), 0.108, "plant")
            scope.cylinder((a, -18.54, 11.2), (a, -18.45, 11.17), 0.067, "shade")
            scope.cylinder((a, -19.08, 11.34), (a, -19.06, 11.34), 0.091, "shade")

        scope.box(x, -18.604, 10.97, 0.18, 0.045, 0.17, "metal")
        scope.box(x, -18.578, 11.04, 0.092, 0.014, 0.026, "shade")
        for pt in scope.points[first:]:
            pt.y += edge(x) + 19.87


def atrium(p, lod):
    wood = part(p, "OakPanelling", "Wall")
    stair = part(p, "GrandStair")
    lobby = part(p, "Arrivals", "Wall")
    lobby.box(0, 0, 0.08, 70.9, 37, 0.055, "floor")
    wood.box(-20, 0, 0.135, 0.25, 14.96, 17.08, "oak")
    for s in SIGNS:
        for k in range(-2, 3):
            lobby.box(k * 9.8, s * 7.65, 0.135, 0.54, 0.55, 17.075, "granite")
        for z in (5.05, 9.76, 13.85):
            y = s * (7.63 if z == 5.05 else 6.12)
            width, center = (36.35, 1.825) if z == 5.05 and s < 0 else (40, 0)
            stair.box(center, y, z + 0.92, width, 0.1, 0.09, "rail")
            stair.box(
                0,
                y - s * 0.16,
                z - (0.87 if z == 5.05 else 1.84),
                40,
                0.11,
                0.87 if z == 5.05 else 1.84,
                "pillar",
            )
            if not lod:
                part(p, "GalleryGlass", "Glass").box(
                    center, y, z + 0.04, width, 0.05, 0.87, "glass"
                )
                for i in range(-9, 10):
                    if 2 * i > center - width / 2:
                        stair.box(i * 2, y, z, 0.062, 0.086, 1, "metal")
                for x in range(-16, 20, 4):
                    stair.box(x, y - s * 0.16, z - 0.18, 2.85, 0.135, 0.064, "lamp")
    start = len(stair.points)
    for i, y in enumerate((-5.4, -4.2, -3, 0, 1.2, 2.4)):
        z = 6.7 + 1.52 * (i // 3)
        stair.cylinder((-19.9, y, z), (-19.79, y, z), 0.319, "rail", 24)
        stair.cylinder((-19.79, y, z), (-19.75, y, z), 0.254, "shade", 24)
        if not lod:
            stair.cylinder((-19.75, y, z), (-19.735, y, z), 0.22, "frame", 24)
            stair.cylinder((-19.735, y, z), (-19.721, y, z), 0.192, "shade", 24)
    # Two equal flights and an intermediate landing, entering the west gallery.
    rise = (5.05 - 0.135) / 2
    for i in range(2):
        y = -6.85 + i * 6.4
        z = 0.135 + rise * i
        stair.beam(
            (-18, y, z - 0.16), (-18, y + 4.9, z + rise - 0.16), 3.2, "pillar", 0.32
        )
        stair.box(-18, y + 5.65, z + rise - 0.315, 3.2, 1.5, 0.315, "pillar")
        if not lod:
            for j in range(15):
                stair.box(
                    -18,
                    y + (j + 0.5) * 4.9 / 15,
                    z + j * rise / 15 - 0.065,
                    3.19,
                    4.9 / 15,
                    0.065 + rise / 15,
                    "ceiling",
                )
                stair.box(
                    -18,
                    y + j * 4.9 / 15,
                    z + (j + 1) * rise / 15 - 0.024,
                    3.2,
                    0.042,
                    0.025,
                    "rail",
                )
        for x in (-19.54, -16.45):
            for height in (0.54, 0.81, 1.05):
                stair.beam(
                    (x, y, z + height), (x, y + 4.9, z + height + rise), 0.055, "rail"
                )
                stair.box(
                    x, y + 5.65, z + rise + height - 0.027, 0.055, 1.5, 0.055, "rail"
                )
            if not lod:
                for j in range(6):
                    stair.drum(
                        x,
                        y + 0.98 * j,
                        z + 0.2 * j * rise - 0.07,
                        0.032,
                        1.145,
                        "metal",
                        8,
                    )
    stair.box(-18, 6.725, 4.73, 3.2, 1.55, 0.32, "pillar")
    stair.drum(-18, -1.25, 0.135, 0.23, rise - 0.305, "pillar", 12)
    for x in (-19.54, -16.45):
        stair.drum(x, 5.95, 5.03, 0.032, 1.1, "metal", 8)
        stair.drum(x, 7.5, 5.03, 0.032, 1.1, "metal", 8)
        for height in (0.54, 0.81, 1.05):
            stair.box(x, 6.725, 5.05 + height - 0.027, 0.055, 1.55, 0.055, "rail")
    for pt in stair.points[start:]:
        pt.y = -pt.y
    if not lod:
        # Shallow vertical oak fins trace a wave below the two rows of portholes.
        for i in range(93):
            y = (i - 46) * 0.16
            crest = 5.69 - 0.105 * y + 0.39 * cos(y * 0.54)
            depth = 0.068 + 0.033 * sin(y * 0.82)
            wood.box(-19.875 + depth / 2, y, crest, depth, 0.135, 0.56, "oak")
        for x in (-19.6, -9.8, 0, 9.8, 19.6):
            for side in SIGNS:
                stair.box(x, side * 7.31, 5.48, 0.32, 0.16, 0.52, "frame")
                stair.box(x, side * 7.21, 5.54, 0.24, 0.065, 0.39, "lamp")
    for x, y in ((-10, -3.7), (-10, 0), (-10, 3.7)):
        wood.box(x, y, 0.135, 2.42, 0.94, 0.35, "oak")
        stair.box(x, y, 0.485, 2.48, 1.01, 0.114, "berry")
    counters = part(p, "CheckIn")
    for x in range(8, 27, 3):
        wood.box(x, 9, 0.135, 2.73, 0.89, 1.06, "oak")
        counters.box(x, 9, 1.195, 2.84, 1.06, 0.086, "frame")
        counters.box(x, 9, 2.53, 3, 0.54, 0.78, "ceiling")
        counters.box(x, 9.46, 0.23, 2.72, 0.06, 0.92, "ceiling")
        counters.box(x, 9.50, 0.98, 2.73, 0.035, 0.10, "blue")
        for sign in SIGNS:
            counters.box(x + sign * 0.97, 9.29, 2.81, 1.06, 0.06, 0.23, "blue")
        if not lod:
            counters.extrude_text(
                "ANA",
                x,
                9.30,
                2.925,
                0.68,
                0.19,
                0.026,
                "blue",
                front=False,
                resolution=1,
            )
        counters.box(x, 9.29, 2.66, 2.96, 0.04, 0.06, "lamp")
        counters.box(x, 9, 3.31, 0.074, 0.074, 0.88, "metal")
        if not lod:
            counters.box(x, 9, 1.32, 0.63, 0.11, 0.4, "shade")
            counters.box(x, 9, 1.28, 0.14, 0.15, 0.12, "frame")
            counters.box(x - 1.29, 10.36, 0.135, 0.48, 1.82, 0.29, "louver")
    chairs = part(p, "DepartureSeats")
    for x in (-29, -22, -15, -6, 2, 10, 18, 26):
        for y in (-16, -13.8, -11.6):
            chairs.box(x, y, 5.35, 4.7, 0.13, 0.12, "frame")
            for a in (-1.8, 1.8):
                for s in SIGNS:
                    chairs.beam(
                        (x + a, y + s * 0.38, 5.05), (x + a, y, 5.43), 0.063, "metal"
                    )
            if lod:
                chairs.box(x, y, 5.48, 4.68, 0.53, 0.095, "mint")
                chairs.box(x, y + 0.28, 5.55, 4.68, 0.096, 0.51, "mint")
                continue
            for j in range(7):
                a = x + (j - 3) * 0.676
                # Chamfer the cushion shoulder and round the front lip of the seat.
                chairs.loft(
                    [
                        [
                            (xx, y + dy, 5.47 + dz)
                            for dy, dz in (
                                (-0.253, 0.01),
                                (-0.271, 0.043),
                                (-0.245, 0.089),
                                (-0.18, 0.104),
                                (0.23, 0.085),
                                (0.26, 0.045),
                                (0.24, 0),
                                (-0.20, 0),
                            )
                        ]
                        for xx in (a - 0.311, a + 0.311)
                    ],
                    "mint",
                )
                chairs.loft(
                    [
                        [
                            (a + dx, y + 0.21 + 0.29 * dz + depth, 5.51 + dz)
                            for dx, dz in (
                                (-0.24, 0),
                                (0.24, 0),
                                (0.31, 0.16),
                                (0.31, 0.51),
                                (0.276, 0.56),
                                (-0.276, 0.56),
                                (-0.31, 0.51),
                                (-0.31, 0.16),
                            )
                        ]
                        for depth in (-0.048, 0.048)
                    ],
                    "mint",
                )
                chairs.box(a, y + 0.23, 5.57, 0.64, 0.107, 0.119, "rail")
                chairs.beam((a, y, 5.37), (a, y + 0.29, 5.54), 0.12, "metal")
                chairs.beam(
                    (a + 0.32, y + 0.27, 5.72),
                    (a + 0.32, y - 0.16, 5.69),
                    0.037,
                    "frame",
                )
    lounge = part(p, "DepartureLounge")
    lounge.box(0, -9.14, 5.05, 68, 0.12, 0.17, "frame")
    lounge.box(0, -9.13, 7.56, 68, 0.11, 0.31, "ceiling")
    for x in (-27, -10, 7, 25):
        lounge.box(x, -9.21, 5.05, 2.8, 0.15, 2.3, "frame")
        for sign in SIGNS:
            lounge.box(x + sign * 0.65, -9.3, 5.08, 1.25, 0.058, 2.19, "metal")
            lounge.box(x + sign * 0.65, -9.34, 5.84, 1.08, 0.042, 1.26, "shade")
        lounge.box(x, -9.33, 7.41, 2.9, 0.12, 0.21, "green")
        lounge.box(x, -9.4, 7.46, 1, 0.047, 0.086, "lamp")
    if not lod:
        for x in range(-30, 34, 6):
            lounge.drum(x, -17.99, 5.05, 0.183, 2.87, "metal", 16)
            lounge.drum(x, -17.99, 5.05, 0.24, 0.15, "frame", 16)
            lounge.drum(x, -17.99, 7.77, 0.24, 0.15, "frame", 16)
        for a, b in ((-35, -12.25), (-8.43, 35)):
            for z in (5.53, 6.04):
                lounge.cylinder((a, -17.93, z), (b, -17.93, z), 0.041, "rail", 10)
        for x in (-10.4, 13, 30.5):
            lounge.box(x, -14, 7.06, 1.81, 0.18, 0.61, "frame")
            lounge.box(x, -14.11, 7.13, 1.65, 0.052, 0.45, "shade")
            for i in range(4):
                lounge.box(
                    x - 0.12,
                    -14.146,
                    7.18 + i * 0.097,
                    1.12 - i * 0.16,
                    0.024,
                    0.028,
                    "sign" if i else "yellow",
                )
            for sign in SIGNS:
                lounge.drum(x + sign * 0.57, -14, 7.67, 0.035, 0.25, "metal", 8)
    lights = part(p, "InteriorLighting")
    # The visible lower face sits flush with the ceiling tiles.
    for x in range(-32, 33, 4 if not lod else 8):
        for y in (-11.5, -15.7):
            lights.box(x, y, 7.898, 3.22, 0.21, 0.016, "metal")
            lights.box(x, y, 7.895, 3.16, 0.165, 0.016, "diffuser")
    for z in (4.16, 7.89, 11.99, 15.87):
        for s in SIGNS:
            if z == 7.89 and s < 0:
                continue
            for x in range(-32, 33, 4 if not lod else 8):
                for y in (11, 16) if z != 11.99 or s > 0 else (10,):
                    lights.box(x, s * y, z - 0.073, 3.18, 0.17, 0.075, "lamp")
                    if not lod:
                        lights.box(x, s * y, z - 0.04, 3.35, 0.36, 0.075, "metal")


def piers(p, lod):
    for spot, (x, end) in ENDS.items():
        name = f"Pier{spot}"
        floor = part(p, name, "Wall")
        roof = part(p, name + "Roof", "Roof")
        glass = part(p, name + "Glass", "Glass")
        frame = part(p, name + "Steel")
        root = -19 if spot == 4 else -18.55
        length = root - end
        y = (end + root) / 2
        floor.box(x, y, 4.44, 3.8, length, 0.61, "band")
        roof.box(x, y, 7.52, 3.8, length, 0.4, "roof")
        if spot == 4:
            floor.box(39.77, -17, 4.44, 7.345, 4, 0.61, "band")
            roof.box(39.77, -17, 7.52, 7.345, 4, 0.4, "roof")
            glass.box(39.78, -15.1, 5.05, 7.24, 0.1, 2.47, "glass")
            glass.box(43.34, -16.85, 5.05, 0.1, 3.5, 2.47, "glass")
            glass.box(37.79, -18.87, 5.05, 3.9, 0.1, 2.47, "glass")
            floor.box(42.4, -16.5, -0.8, 0.65, 0.65, 5.24, "concrete")
        bays = (10, 6, 3)[lod]
        for s in SIGNS:
            a = x + 1.77 * s
            glass.box(a, y, 5.05, 0.074, length, 2.47, "glass")
            for j in range(bays + 1):
                b = end + j * length / bays
                frame.box(
                    a, b + 0.065 if not j else b, 5.05, 0.132, 0.126, 2.47, "metal"
                )
                if j < bays and not lod:
                    frame.beam(
                        (a, b + 0.045, 5.1 if j % 2 else 7.47),
                        (a, b + length / bays, 7.47 if j % 2 else 5.1),
                        0.083,
                        "metal",
                    )
            if lod < 2:
                frame.box(a, y, 5.81, 0.115, length, 0.062, "metal")
                frame.drum(a, end + 0.43, 7.92, 0.12, 0.28, "red", 10)
                frame.box(a, y, 7.46, 0.15, length, 0.1, "frame")
        for j in range(3):
            b = end + 1.9 + j * (length - 4) / 2
            floor.box(x, b, -0.8, 0.62, 0.72, 5.24, "concrete")
            frame.box(x, b, 4, 3.68, 0.77, 0.44, "frame")
            if lod < 2:
                frame.box(x, b, 7.4, 0.19, 3.57, 0.12, "lamp")
                for s in SIGNS:
                    frame.beam((x, b, 2.74), (x + 1.5 * s, b, 4.09), 0.21, "metal")

        if lod < 2:
            frame.box(x, y, 7.475, 3.4, length, 0.045, "ceiling")
            for s in SIGNS:
                frame.box(x + 1.63 * s, y, 5.054, 0.16, length, 0.165, "pillar")
                frame.box(x + 1.63 * s, y, 5.94, 0.075, length, 0.07, "rail")
        for section in (floor, roof, glass, frame):
            grade(section.points, root, end)


def grade(points, root, end):
    """Connect the 5.05 m lounge floor to the rotunda at 4.00 m."""
    for pt in points:
        if pt.z > 0:
            pt.z -= 1.05 * max(0, (root - pt.y) / (root - end))


def porte(p, lod):
    canopy = part(p, "FoldedCanopy", "Roof")
    supports = part(p, "CanopyColumns")
    concrete = part(p, "CurbPiers", "Wall")
    x, y = coords.inverse("RJNW_Porte", CENTER)
    pitch = 105.5 / 22
    for i in range(22):
        a = x - 52.75 + pitch * i
        low, high = (4.62, 5.88) if i % 2 == 0 else (5.88, 4.62)
        canopy.loft(
            [
                [
                    (xx, y + dy, z + dz)
                    for dy, dz in ((-4.05, 0), (4.05, 0), (4.05, 0.26), (-4.05, 0.26))
                ]
                for xx, z in ((a, low), (a + pitch, high))
            ],
            "cap",
            sides={0: "bronze"},
        )
        if lod < 2:
            for s in SIGNS:
                supports.beam(
                    (a, y + s * 4, low),
                    (a + pitch, y + s * 4, high),
                    0.157,
                    "plant",
                    0.39,
                )
                supports.beam(
                    (a, y + s * 2.28, low - 0.09),
                    (a + pitch, y + s * 2.28, high - 0.09),
                    0.14,
                    "metal",
                    0.2,
                )
                supports.box(
                    a + pitch / 2, y + s * 1.7, 5.035, 0.36, 1.08, 0.15, "frame"
                )
                supports.box(
                    a + pitch / 2, y + s * 1.7, 5.016, 0.31, 0.99, 0.026, "lamp"
                )
    for i in range(12):
        a = x - 52.75 + 2 * pitch * i
        concrete.drum(
            a, y, -0.8, 0.31, 5.46 if lod == 2 else 3.88, "concrete", 8 if lod else 16
        )
        if lod < 2:
            supports.drum(a, y, 3.02, 0.36, 0.20, "frame", 12)
            supports.drum(a, y, -0.8, 0.35, 1.19, "frame", 10)
            supports.drum(a, y, 3.2, 0.114, 1.46, "metal", 8)
            for s in SIGNS:
                for t in SIGNS:
                    dx = (
                        s * 2.93
                        if 0 < i < 11
                        else (1 if i == 0 else -1) * (1.3 if s < 0 else 2.93)
                    )
                    supports.beam(
                        (a, y, 3.14),
                        (a + dx, y + t * 2.28, 4.58 + abs(dx) * 1.26 / pitch),
                        0.17,
                        "metal",
                    )
    if not lod:
        for x0 in (-24.5, -3.5, 17.5):
            for q in (-3.08, 3.08):
                supports.drum(x0 + q, 22.2, -0.8, 0.112, 1.69, "metal", 12)
                supports.drum(x0 + q, 22.2, 0.68, 0.117, 0.092, "yellow", 12)
    # The short link closes the gap between the vestibules and the curb roof.
    canopy.box(0, 20.86, 4.24, 63, 3.43, 0.23, "roof")
    for a in range(-28, 29, 7):
        supports.box(a, 20.85, 4.09, 0.16, 3.53, 0.16, "frame")
        if lod < 2:
            supports.box(a, 20.85, 4.07, 2.4, 0.23, 0.16, "lamp")


def walkway(p, lod):
    x, y = coords.inverse("RJNW_Parking_Canopy", CENTER)
    frame = part(p, "ParkingTruss")
    glass = part(p, "ParkingRoof", "Glass")
    for j in range(2):
        yy = y + (j - 0.5) * 17.75 + 3.3
        glass.box(x, yy, 5.98, 7.6, 17.75, 0.07, "glass")
        for s in SIGNS:
            frame.box(x + 3.76 * s, yy, 5.87, 0.149, 17.75, 0.23, "metal")
            frame.box(x + 2.63 * s, yy, 4.92, 0.15, 17.75, 0.16, "metal")
            for k in (-1, 0, 1):
                b = yy + k * 7.9
                frame.drum(
                    x + 2.63 * s, b, -0.8, 0.208, 5.84, "rail", 12 if not lod else 6
                )
                if lod < 2:
                    frame.drum(x + 2.63 * s, b, -0.8, 0.28, 1.21, "metal", 8)
                    frame.box(x + 2.63 * s, b, 4.83, 0.52, 0.5, 0.23, "frame")

        if lod == 2:
            continue
        count = 12 if not lod else 6
        for k in range(count + 1):
            b = yy - 8.875 + 17.75 * k / count
            frame.box(x, b, 5.84, 7.58, 0.073, 0.14, "metal")
            if k == count:
                break
            c = b + 8.875 / count
            frame.box(x, c, 4.95, 5.28, 0.082, 0.08, "metal")
            if k % (3 if not lod else 2) == 1:
                frame.box(x, c, 4.85, 3.36, 0.50, 0.10, "frame")
                frame.box(x, c, 4.82, 3.24, 0.44, 0.04, "diffuser")
            for s in SIGNS:
                for t in SIGNS:
                    frame.beam(
                        (x + s * 2.63, c, 5),
                        (x + s * 3.72, c + t * 8.875 / count, 5.9),
                        0.071,
                        "metal",
                    )
                    if not lod:
                        frame.beam(
                            (x + s * 2.63, c, 5),
                            (x + s * 1.39, c + t * 8.875 / count, 5.9),
                            0.057,
                            "metal",
                        )
                        frame.beam(
                            (x, c, 5),
                            (x + s * 1.39, c + t * 8.875 / count, 5.9),
                            0.057,
                            "metal",
                        )
        for k in (-2, -1, 0, 1, 2):
            frame.box(x + 1.39 * k, yy, 5.87, 0.068, 17.75, 0.091, "metal")
    if lod < 2:
        markers = part(p, "ParkingMarkers")
        for side, colors in ((1, ("green", "yellow")), (-1, ("yellow", "orange"))):
            center = x + side * 7.9
            b = y + 18.3
            for s, key in zip(SIGNS, colors, strict=True):
                a = center + s * 0.97
                markers.drum(a, b, -0.8, 0.093, 10.38, "metal", 10)
                markers.box(a, b, 3.7, 0.39, 0.31, 5.26, key)
                markers.box(a, b, 9.4, 0.62, 0.46, 0.14, "frame")
                markers.box(a, b, 9.36, 0.55, 0.41, 0.055, "lamp")
            for z in (3.48, 9.09):
                markers.box(center, b, z, 1.94, 0.12, 0.11, "metal")
    clock = part(p, "PoleClock")
    a, b = x + 10.8, y + 17.1
    clock.drum(a, b, -0.8, 0.21, 10.63, "metal", 12)
    clock.box(a, b, 9.77, 2, 2, 2, "metal")
    clock.drum(a, b, 11.77, 0.036, 1.94, "rail", 8)
    if lod == 2:
        return
    for s in SIGNS:
        for side in (0, 1):

            def pos(u, v, d=1.052, s=s, side=side):
                return (
                    a + s * (d if side else u),
                    b + s * (-u if side else d),
                    10.77 + v,
                )

            clock.box(
                *pos(0, -0.91, 1.01),
                0.04 if side else 1.82,
                1.82 if side else 0.04,
                1.82,
                "clock",
            )
            for i in range(12):
                u, v = sin(i * pi / 6), cos(i * pi / 6)
                clock.beam(
                    pos(0.811 * u, 0.811 * v), pos(0.864 * u, 0.864 * v), 0.034, "shade"
                )
            clock.beam(pos(0, 0), pos(0.46, 0.24), 0.083, "shade")
            clock.beam(pos(0, 0), pos(-0.51, 0.45), 0.061, "shade")


def solar_array(panel, lod):
    # Two ranks of modules along the apron edge of the lantern.
    panel.box(0, -9.4, 17.47, 36.2, 3.76, 0.18, "frame" if lod < 3 else "sage")
    panel.box(0, -9.4, 17.65, 36, 3.56, 0.085, "solar")
    if lod < 2:
        for x in range(-18, 19, 2):
            panel.box(x, -9.4, 17.69, 0.042, 3.6, 0.064, "metal")
        for y in (-11.18, -9.4, -7.62):
            panel.box(0, y, 17.69, 36.08, 0.04, 0.064, "metal")


def rooftop(p, lod):
    solar_array(part(p, "Photovoltaics"), lod)
    for i, (x, y) in enumerate(((-29, 5), (-26.4, 5), (28, -4))):
        unit = part(p, f"Chiller{i + 1}")
        unit.box(x, y, 17.47, 2.1, 1.45, 0.13, "frame")
        unit.box(x, y, 17.6, 1.92, 1.31, 0.84, "plant", "louver", "louver")
        if lod == 2:
            continue
        for s in SIGNS:
            a = x + s * 0.48
            unit.drum(a, y, 18.44, 0.41, 0.055, "frame", 12)
            unit.drum(a, y, 18.495, 0.37, 0.025, "louver", 12)
            if not lod:
                unit.drum(a, y, 18.52, 0.07, 0.04, "metal", 10)
                for k in range(-3, 4):
                    unit.box(
                        a,
                        y + k * 0.09,
                        18.526,
                        2 * sqrt(0.136 - (k * 0.09) ** 2),
                        0.018,
                        0.016,
                        "metal",
                    )
    if lod == 2:
        return
    steel = part(p, "LetterSupports")
    for s, text, w in ((1, "のと里山空港", 11.7), (-1, "NOTO AIRPORT", 14.6)):
        letters = part(p, "Satoyama" if s > 0 else "Noto")
        letters.extrude_text(
            text,
            0,
            19.7 * s,
            18.36,
            w,
            1.38,
            0.235,
            "sign",
            front=s < 0,
            resolution=1 if lod else 3,
        )
        # Positive Y faces the parking lot. The returns and backs are unlit.
        # link_parts caches UVs by chart identity. Sharing the front chart
        # would also reuse its emissive atlas coordinates on the rear cap.
        rear_chart = next(iter(letters.charts.values())).copy()
        for index, face in enumerate(letters.faces):
            if not all(s * letters.points[v].y > 19.8 for v in face):
                letters.keys[index] = "frame"
                if index in letters.charts:
                    letters.charts[index] = rear_chart
        for h in (17.68, 18.58):
            steel.box(0, 19.51 * s, h, w, 0.09, 0.089, "frame")
        for i in range(-4, 5):
            x = i * w / 9
            steel.box(x, 19.52 * s, 17.47, 0.084, 0.11, 1.37, "metal")
            steel.beam((x, 19.52 * s, 18.74), (x, 18.2 * s, 17.47), 0.081, "metal")
    part(p, "Okunoto").extrude_text(
        "奥能登行政センター",
        -26.8,
        20.69,
        8.84,
        13.5,
        0.83,
        0.15,
        "sign",
        front=False,
        resolution=1 if lod else 2,
    )


def distant(p):
    far = part(p, "Silhouette", "Lod3")
    far.box(0, 0, -0.8, 71, 37.5, 16.81, "windows")
    for z, h in ((4.18, 0.87), (7.92, 1.84), (12.02, 1.83), (15.91, 1.56)):
        far.box(0, 0, z, 75.1, 41.2, h, "band")
    far.box(0, 0, 17.47, 74.8, 41, 0.13, "sage")
    solar_array(far, 3)
    far.arch_vault(0, 0, 17.58, 40, 12, 3, 2.95, "windows", 6)
    for x, y in ENDS.values():
        first = len(far.points)
        far.box(x, (y - 18) / 2, 4.44, 3.8, -18 - y, 0.61, "band")
        far.box(x, (y - 18) / 2, 5.05, 3.8, -18 - y, 2.48, "windows")
        far.box(x, (y - 18) / 2, 7.53, 3.82, -18 - y, 0.4, "sage")
        far.box(x, y + 3, -0.8, 0.74, 0.85, 5.25, "band")
        grade(far.points[first:], -18, y)
    far.box(38.4, -17, 4.45, 10, 4, 3.47, "windows")
    x, y = coords.inverse("RJNW_Porte", CENTER)
    far.loft(
        [
            [
                (x - 52.75 + 105.5 * i / 22, y + dy, 4.62 + 1.26 * (i % 2) + dz)
                for dy, dz in ((-4.05, 0), (4.05, 0), (4.05, 0.31), (-4.05, 0.31))
            ]
            for i in range(23)
        ],
        "sage",
        sides={0: "bronze", 1: "band", 3: "band"},
    )
    for i in range(6):
        far.box(
            x - 52.75 + round(i * 11 / 5) * 105.5 / 11,
            y,
            -0.8,
            0.54,
            0.54,
            5.61,
            "band",
        )
    x, y = coords.inverse("RJNW_Parking_Canopy", CENTER)
    y += 3.3
    far.box(x, y, 5.46, 7.6, 35.5, 0.6, "sage")
    for s in SIGNS:
        for t in SIGNS:
            far.box(x + s * 2.63, y + t * 14, -0.8, 0.42, 0.42, 6.26, "band")


def draw(parts, lod):
    if lod == 3:
        distant(parts)
    else:
        for component in (shell, vault, deck, piers, porte, walkway, rooftop):
            component(parts, lod)
        if lod < 2:
            atrium(parts, lod)


def edit_test(objects):
    for v in objects["EntranceMullion"].data.vertices:
        v.co.x *= 1.4
    for v in objects["Chiller1"].data.vertices:
        v.co.x += 0.7
    return "EntranceMullion", "Chiller1"
