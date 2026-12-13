# SPDX-License-Identifier: GPL-3.0-or-later
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from airports.ROMY.scenery.cargo.details import plant, slope, window  # noqa: E402
from airports.ROMY.scenery.jetway.geometry import SIDES, build  # noqa: E402

SPEC = json.loads((HERE / "spec.json").read_text())["design"]


def draw(p, lod):
    w, d = SPEC["main_footprint_m"]
    # A clear centre aisle exposes the travelling crane through the sliding doors.
    p["Slab"].box(0, 0, -0.8, w, d, 0.98, "frame")
    p["Rear"].box(0, -15.86, 0.18, 23.54, 0.28, 7.18, "rib")
    for s in SIDES:
        p["Sides"].box(s * 11.885, 0, 0.18, 0.23, d, 8.31, "rib")
        slope(p["Roof"], s, 0, 12.56, 10.55, 8.65, 33, 0.245, "rib", True)
        p["Doors"].box(s * 7.87, 16, 0.18, 8.19, 0.23, 7.18, "roof")
        pts = [
            (x, s * (15.76 + t), z)
            for t in (0, 0.32)
            for x, z in [(-12, 7.36), (12, 7.36), (12, 8.49), (0, 10.4), (-12, 8.49)]
        ]
        faces = [tuple(range(5)), tuple(range(5, 10))]
        faces.extend((i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5))
        p["Gables"].solid(pts, [(f, "wall") for f in faces])
    if lod == 3:
        p["Aisle"].box(0, 15.83, 0.18, 7.55, 0.12, 7.18, "rubber")
        return
    p["Ridge"].box(0, 0, 10.43, 0.49, 33.1, 0.23, "band")
    p["Sign"].box(0, 16.11, 7.65, 5, 0.16, 0.92, "frame", None, "sign")
    p["Crane"].box(0, 2, 7.17, 20.46, 1, 0.62, "stripe")
    for s in SIDES:
        p["Jambs"].box(s * 3.82, 16.18, 0.18, 0.21, 0.22, 7.13, "stripe")
        p["Eaves"].box(s * 12.5, 0, 8.35, 0.22, 33.15, 0.39, "band")
        p["Rails"].box(s * 9.4, 0, 6.67, 0.39, 31.9, 0.51, "band")
        if lod == 2:
            window(p, lod, s * 7.87, 16.115, 4.37, 7.71, 1.29, 1)
            window(p, lod, s * 12, 0, 4.58, 25, 1.65, s, True)
            continue
        for i in range(5):
            u = s * (4.52 + 1.61 * i)
            window(p, lod, u, 16.115, 4.37, 1.19, 1.29, 1)
            if not lod:
                p["DoorSeams"].box(
                    u + s * 0.78, 16.17, 0.18, 0.074, 0.15, 7.18, "frame"
                )
        for j in range(4):
            window(p, lod, s * 12, -11.25 + j * 7.5, 4.58, 4.7, 1.65, s, True)
        for y in (-12, -4, 4, 12):
            p["Hangers"].box(s * 6, y, 7.72, 0.11, 0.11, 1.72, "frame")
            p["WorkLights"].box(s * 6, y, 7.62, 2.51, 0.36, 0.11, "lamp")
            if not lod:
                p["Brackets"].beam(
                    (s * 11.61, y, 5.3), (s * 9.4, y, 6.76), 0.18, "frame"
                )
                p["Columns"].box(s * 11.61, y, 0.18, 0.21, 0.29, 8.16, "frame")
                p["Truss"].beam((s * 11.61, y, 8.33), (0, y, 10.23), 0.25, "frame")
                p["Truss"].beam(
                    (s * 11.61, y, 6.62), (s * 8.86, y, 8.71), 0.17, "frame"
                )
                p["Cabinets"].box(
                    s * 10.67, y, 0.18, 1.14, 3.2, 2.31, "band", "vent", "vent"
                )
        p["Floodlights"].box(s * 5, 16.21, 7.51, 2.4, 0.29, 0.14, "lamp")
    if lod < 2:
        for x in (-8, 0, 8):
            window(p, lod, x, -16, 2.12, 4.1, 1.87, -1)
        p["Trolley"].box(-3, 2, 6.88, 1.31, 1.24, 0.45, "frame")
        p["Lift"].drum(-3, 2, 4.21, 0.047, 2.67, "rubber", 8)
        p["Lift"].box(-3, 2, 3.9, 0.38, 0.34, 0.35, "stripe")
        for s in SIDES:
            p["Guides"].box(3.4 * s, 1, 0.18, 0.15, 26, 0.025, "stripe")
    plant(p, lod, 0, -7, 10.25)


build(HERE, draw)
