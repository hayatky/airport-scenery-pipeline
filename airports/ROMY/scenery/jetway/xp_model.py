# SPDX-License-Identifier: GPL-3.0-or-later
"""ROMY-specific bridge geometry in the local frame of the parked tunnel."""

import sys
from itertools import pairwise
from math import ceil, radians, sqrt, tan
from pathlib import Path

from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from airports.ROMY.scenery.jetway.geometry import SIDES, build  # noqa: E402
from airports.ROMY.scenery.jetway.xp_layout import AERIAL_GATES, GATES  # noqa: E402


def pier(p, lod, gate, rise=None):
    length, heading = gate.pier()
    rot = Matrix.Rotation(radians(gate.parked[0] - heading), 3, "Z")
    span = length - 1.3
    mid = -length + span / 2
    panels = round(span / 2.5)
    pitch = span / panels
    deck = p["Fixed"]
    deck.box(0, mid, 3.49, 3.28, span, 0.51)
    deck.box(0, mid, 6.72, 3.48, span, 0.35, "roof")
    for s in SIDES:
        p["Glass" if lod < 3 else "Windows"].box(
            s * 1.46, mid, 4, 0.04, span, 2.72, "glass" if lod < 3 else "night"
        )
        if lod == 3:
            continue
        for z in (3.975, 6.305):
            deck.box(s * 1.58, mid, z, 0.17, span, 0.47, "band")
        if lod < 2:
            for i in range(panels):
                y = -length + i * pitch
                p["Jambs"].box(s * 1.59, y + 0.1, 4.385, 0.14, 0.14, 2.04, "roof")
                for k in SIDES if not lod else [(-1) ** i]:
                    x = s * (1.65 + k * 0.056)
                    p["Truss"].beam(
                        (x, y, 5.375 - k * 1.02),
                        (x, y + pitch, 5.375 + k * 1.02),
                        0.14,
                        "roof",
                    )
                if not lod or i % 3 == 0:
                    p["Lighting"].box(
                        s * 1.37, y + pitch / 2, 6.105, 0.16, 1.48, 0.14, "lamp"
                    )
            p["Signs"].box(s * 1.69, -length + 4, 3.385, 0.08, 2.35, 0.56, "sign")

    # Compute the MSFS slope before the end cut so both portal corners
    # meet the same sill. Keep the original X-Plane grade when unspecified.
    def height(y):
        return -1.065 * y / length if rise is None else rise * (-y - 1.3) / span

    for part in p.values():
        for v in part.points:
            station = v.y
            # Cut the end square to the terminal facade with a 12 cm overlap.
            if v.y < -length + 0.9:
                v.y += (v.x * tan(radians(heading - 308.385443)) - 0.12) * (
                    1 - (v.y + length) / 0.9
                )
            v.z += height(v.y if rise is None else station)
            v.xyz = rot @ v
    spans = ceil(length / 19)
    for j in range(1, spans):
        y = -length * j / spans
        top = 3.50 + (1.065 * j / spans if rise is None else height(y))
        foot = p["Support"]
        foot.box(0, y, -0.8, 0.92, 0.92, top + 0.8)
        if lod < 3:
            foot.box(0, y, -0.8, 1.36, 1.36, 1.05, "frame")
            foot.box(0, y, top - 0.33, 3.3, 0.95, 0.34, "frame")
            foot.box(0, y, 0.36, 0.95, 0.95, 0.46, "stripe")
    for v in p["Support"].points:
        v.xyz = rot @ v


def pad(part, x0, x1, lower, upper):
    """Closed pad between two (height, nose reach, tail reach) sections."""
    points = []
    for height, start, end in (lower, upper):
        for x, reach in ((x0, 2.51), (x1, 2.51), (x1, end), (x0, start)):
            # Grade the flexible lip to compensate the projected tunnel pitch.
            z = height + 0.10 + 0.059 * x + 0.052 * (reach - 2.8)
            points.append((x, 11 + reach, 4 + z))
    faces = [
        (0, 1, 2, 3),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7),
        (2, 7, 6),
        (3, 0, 4, 7),
    ]
    part.solid(points, [(face, "rubber") for face in faces])


def seal(hood):
    # Gate 3, closed B738 L1. Height above sill, reach from the cab axis at
    # the nose jamb, centre and aft jamb. Only the rubber compresses into skin.
    sections = [
        (-0.26, 3.14, 3.02, 3.05),
        (0.00, 3.05, 2.95, 2.97),
        (0.50, 2.99, 2.86, 2.87),
        (1.00, 3.06, 2.92, 2.92),
        (1.50, 3.32, 3.14, 3.12),
        (1.70, 3.51, 3.30, 3.27),
        (1.80, 3.65, 3.40, 3.35),
        (1.90, 3.83, 3.53, 3.47),
    ]

    def edge(row, x0, x1):
        height, nose, mid, aft = row

        def reach(x):
            return mid + abs(x) / 1.24 * ((nose if x < 0 else aft) - mid)

        return height, reach(x0), reach(x1)

    for i, (bottom, top) in enumerate(pairwise(sections)):
        spans = [(-1.24, -1.08), (1.08, 1.24)]
        if i in (0, len(sections) - 2):
            spans.extend([(-1.08, 0), (0, 1.08)])
        for x0, x1 in spans:
            pad(hood, x0, x1, edge(bottom, x0, x1), edge(top, x0, x1))
    # Transition from the full-height pleats to the lower weather seal.
    hood.box(0, 13.49, 5.79, 2.46, 0.11, 0.76, "rubber")


def structure(p, lod, gate, standard=False, extra=0, rise=None):
    pier(p, lod, gate, rise)
    n = (24, 16, 12, 6)[lod]
    base = p["Foundation"]
    hub = p["Rotunda"]
    if lod == 3:
        base.box(
            0, -0.95 if standard else 0, -0.8, 1.8, 1.8, 4.60 if standard else 4.56
        )
        hub.box(0, 0, 3.79 if standard else 3.6, 4, 4, 3.6)
    else:
        # Standard cable sweeps forward at heights 2.524–3.775 m. Keep
        # the pedestal aft of the yaw axis and the deck above the cable.
        offset = -0.95 if standard else 0
        for z, r, h, key in [
            (-0.8, 1.21, 1.03, "frame"),
            (0.23, 0.86, 2.95, "wall"),
            (3.18, 1.0 if standard else 1.36, 0.61 if standard else 0.41, "frame"),
        ]:
            base.drum(0, offset, z, r, h, key, n)
        deck = 3.79 if standard else 3.59
        base.drum(0, 0, deck, 2.16, 4 - deck, "band", n)
        hub.drum(0, 0, 4, 2.01, 2.78, "wall", n)
        hub.drum(0, 0, 6.78, 2.17, 0.47, "roof", n)
        if lod < 2:
            p["VentEast"].drum(0, 0, 7.25, 0.24, 0.23, "red", 8)
    if standard:
        return
    # Three nested skins with 0.33/0.34 m overlap at full extension.
    for i, (name, start, end) in enumerate(
        [("Inner", 1.35, 9.11), ("Middle", 2.78, 9.53), ("Outer", 3.19, 10.54)]
    ):
        end += extra
        part = p[name]
        w = 1.07 + i * 0.16
        floor = 4 - i * 0.14
        top = 6.32 + i * 0.14
        y = (start + end) / 2
        d = end - start
        if lod == 3:
            part.box(0, y, floor - 0.1, 2 * w, d, top - floor + 0.2, "rib")
            continue
        part.box(0, y, floor - 0.10, 2 * w, d, 0.10, "frame")
        part.box(0, y, top, 2 * w, d, 0.10, "roof")
        for s in SIDES:
            part.box(s * (w - 0.04), y, floor, 0.08, d, top - floor, "rib")
            if lod < 2:
                for z in (floor, top - 0.13):
                    part.box(s * w, y, z, 0.064, d, 0.13, "frame")
                for a in (start + 0.08, end - 0.08):
                    part.box(
                        s * w, a, floor - 0.11, 0.08, 0.16, top - floor + 0.22, "band"
                    )
    if not lod:
        for y in (6.55 + extra, 8.1 + extra):
            p["OuterClimate"].box(0, y, 6.70, 1.22, 1.13, 0.64, "roof", "vent")
            p["OuterClimate"].drum(0, y, 7.34, 0.41, 0.06, "frame", 12)


def draw(p, lod, gate, standard=False):
    structure(p, lod, gate, standard)
    if standard:
        return
    n = (24, 16, 12, 6)[lod]
    cab = p["Cab"]
    hood = p["Hood"]
    if lod == 3:
        cab.box(0, 11, 3.76, 2.96, 2.6, 2.95)
        hood.box(0, 13.08, 3.81, 2.49, 1.72, 2.52, "rubber")
    else:
        for z, r, h, key in [
            (3.76, 1.56, 0.24, "frame"),
            (4, 1.48, 2.46, "wall"),
            (6.46, 1.56, 0.26, "roof"),
        ]:
            cab.drum(0, 11, z, r, h, key, n)
        for s in SIDES:
            cab.box(s * 1.45, 11, 4.87, 0.10, 0.97, 1.02, "office")
        cab.box(0, 12.91, 3.81, 2.45, 1.38, 0.19, "band")
        cab.box(0, 13.52, 3.76, 2.45, 0.16, 0.22, "rubber")
        cab.box(0, 12.48, 6.27, 1.18, 0.11, 0.10, "lamp")
        # Recessed roller shutter behind the flexible hood, short of the bumper.
        cab.box(0, 12.505, 4, 2.16, 0.055, 2.31, "frame")
        for s in SIDES:
            cab.box(s * 1.045, 12.56, 4, 0.09, 0.12, 2.38, "band")
        if not lod:
            for j in range(19):
                cab.box(0, 12.543, 4.025 + j * 0.117, 1.995, 0.02, 0.108, "roof")
            cab.box(0, 12.56, 4.07, 0.47, 0.065, 0.042, "frame")
            cab.box(0, 12.67, 6.31, 1.44, 0.16, 0.08, "lamp")
        seal(hood)
        folds = 12 if not lod else 5
        for i in range(folds):
            y = 12.13 + (i + 0.5) * 1.43 / folds
            w = 1.14 + 0.06 * (i % 2)
            for s in SIDES:
                hood.box(s * w, y, 4, 0.15, 1.43 / folds, 2.44, "rubber")
            hood.box(
                0, y, 6.44, w * 2 + 0.15, 1.43 / folds, 0.12 + 0.05 * (i % 2), "rubber"
            )
    chassis(p, lod, n)


def chassis(p, lod, n):
    bogie = p["Bogie"]
    bogie.box(0, 8, 0.82, 3.18, 0.46, 0.36, "stripe")
    for s, key in [(-1, "WheelLeft"), (1, "WheelRight")]:
        x = s * 1.53
        p["OuterLift"].box(x, 8, 1.68, 0.25, 0.42, 5.13, "band")
        p["Pistons"].box(x, 8, 1, 0.16, 0.26, 3.06, "frame")
        wheel = p[key]
        wheel.drum(
            s * 1.0 - 0.19, 8, 0.4, 0.4, 0.38, "rubber", n if lod < 3 else 4, True
        )
        if lod < 3:
            wheel.drum(s * 1.0 - 0.22, 8, 0.4, 0.24, 0.44, "roof", n, True)
            bogie.box(s * 0.72, 8, 0.36, 0.18, 0.3, 0.52, "frame")
            p["OuterLift"].beam((x, 8, 2.16), (x, 6.52, 3.62), 0.096, "frame")
            if not lod:
                for y in (7.82, 8.18):
                    p["OuterLift"].drum(x + s * 0.13, y, 1.84, 0.027, 4.98, "frame", 8)
                p["OuterLift"].box(x, 8, 6.81, 0.31, 0.47, 0.24, "roof")
    if lod == 3:
        return
    bogie.drum(-1, 8, 0.4, 0.12, 2, "band", n, True)
    run = sqrt(7**2 - 3.8**2)
    p["OuterLanding"].box(2.09, 9.91, 3.84, 1.16, 1.16, 0.16, "band")
    if lod < 2:
        for x in (1.73, 2.55):
            p["OuterLanding"].box(x, 10.44, 4, 0.06, 0.06, 1.05, "frame")
        p["OuterLanding"].box(2.14, 10.44, 5, 0.87, 0.06, 0.05, "roof")
        p["OuterLanding"].box(2.55, 9.9, 5, 0.06, 1.09, 0.05, "roof")
    stairs = p["StairFlight"]
    for x in (1.73, 2.55):
        for h in (-0.09, 1):
            stairs.beam((x, 9.35, 4 + h), (x, 9.35 - run, 0.2 + h), 0.07, "frame")
        for j in range(6):
            stairs.box(
                x, 9.35 - run * j / 5, 3.9 - 3.8 * j / 5, 0.05, 0.05, 1.14, "roof"
            )
        if lod < 2:
            p["StairCaster"].drum(
                x - 0.05, 9.35 - run, 0.11, 0.11, 0.1, "rubber", 12, True
            )
    for i in range(20):
        stairs.box(
            2.14,
            9.35 - run * (i + 0.5) / 20,
            3.94 - 0.19 * (i + 1),
            0.82,
            run / 20,
            0.06,
            "roof",
        )


if __name__ == "__main__":
    gates = AERIAL_GATES if "--aerial" in sys.argv else GATES
    gate = gates[int(sys.argv[-1]) - 1]
    standard = "--standard" in sys.argv[sys.argv.index("--") + 1 :]
    build(HERE, lambda parts, lod: draw(parts, lod, gate, standard))
