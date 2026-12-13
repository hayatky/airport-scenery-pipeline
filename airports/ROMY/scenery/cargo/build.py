# SPDX-License-Identifier: GPL-3.0-or-later
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from airports.ROMY.scenery.cargo.details import gable, plant, slope, window  # noqa: E402
from airports.ROMY.scenery.jetway.geometry import SIDES, build  # noqa: E402

SPEC = json.loads((HERE / "spec.json").read_text())["design"]


def draw(p, lod):
    w, d = SPEC["main_footprint_m"]
    from airports.ROMY.scenery.jetway.atlas import STRETCH

    STRETCH.add("roof")
    gable(p["Warehouse"], d, w, 8.06, 9.15, 5.8 if lod < 2 else -0.8)
    if lod < 2:
        p["Dock"].box(0, 0, -0.8, w, d, 0.91, "frame")
        for k in SIDES:
            p["EndWalls"].box(25.91 * k, 0, 0.11, 0.18, d, 5.69, "rib")
        if not lod:
            for i in (1, 2, 4, 6):
                x = -22.75 + 6.5 * i
                for k in SIDES:
                    p["Racks"].box(
                        x + k * 1.84, 0, 0.11, 1.7, 4, 2.25, "frame", "vent", "vent"
                    )
                    p["Racks"].box(x + k * 1.84, 0, 2.36, 1.83, 4.13, 0.15, "stripe")
                    p["Racks"].box(x + k * 1.84, 0, 2.51, 1.44, 3.8, 1.14, "wall")
                    p["DockLights"].box(x, k * 8.99, 5.64, 1.52, 0.25, 0.17, "lamp")
    p["Office"].box(1, -28, -0.8, 53, 11, 4.84)
    p["Parapet"].box(1, -28, 4.04, 53.6, 11.6, 0.26, "wall")
    for s in SIDES:
        slope(p["Canopy"], s, 0, 13.7, 9.43, 7.79, 55, 0.24, "band")
        slope(p["Solar"], s, 0.87, 11.81, 9.54, 8.23, 46.32, 0.085, "roof")
        if lod < 3:
            for v in (1.25, 6.2, 11.4):
                p["SolarSupports"].box(
                    0, s * v, 9.40 - 0.11971 * v, 46, 0.14, 0.18, "frame"
                )
        if lod == 3:
            p["Shutters"].box(0, 9.08 * s, 0, 50, 0.18, 5.78, "vent")
            p["Windows"].box(1, -28 + 5.55 * s, 1, 50, 0.12, 1.75, "night")
            continue
        p["Fascia"].box(0, 9.1 * s, 5.83, 52.2, 0.24, 1.52, "band")
        for i in range(8):
            x = -22.75 + 6.5 * i
            if lod == 2 or i in (0, 3, 5, 7):
                p["Shutters"].box(
                    x,
                    9.04 * s,
                    0,
                    6.23,
                    0.14,
                    5.85,
                    "vent" if i in (0, 3, 5, 7) else "rubber",
                )
            if lod < 2:
                p["Lights"].box(x, 13.59 * s, 7.38, 1.84, 0.27, 0.22, "lamp")
        if lod < 2:
            for i in range(9):
                x = -26 + 6.5 * i
                p["Jambs"].box(x, 9.13 * s, 0, 0.43, 0.51, 7.96, "frame")
                p["Braces"].beam(
                    (x, 9.18 * s, 5.77), (x, 13.38 * s, 7.64), 0.18, "frame"
                )
                if not lod:
                    for k in SIDES:
                        p["Guards"].box(
                            x + k * 0.39, 9.7 * s, 0, 0.19, 0.19, 1.27, "stripe"
                        )
            for i in range(8):
                window(p, lod, -21.75 + 6.5 * i, -28 + 5.5 * s, 1.06, 4.35, 1.55, s)
        else:
            window(p, lod, 1, -28 + 5.5 * s, 1.06, 49, 1.55, s)
    if lod < 3:
        plant(p, lod, 18, -28, 4.3)
        p["Ridge"].box(0, 0, 9.39, 55.46, 0.42, 0.27, "band")
        p["Entry"].box(1, -33.72, 0, 4.1, 0.52, 2.75, "frame", "office")
        p["Entry"].box(1, -34.1, 2.75, 6, 1.7, 0.28, "band")
        p["Sign"].box(1, -34.9, 3, 4, 0.17, 0.85, "frame", "sign")
        if not lod:
            for s in SIDES:
                for j in range(12):
                    x = -21.23 + j * 3.86
                    p["Rails"].beam(
                        (x, s * 0.87, 9.55), (x, s * 11.81, 8.24), 0.041, "frame"
                    )


build(HERE, draw)
