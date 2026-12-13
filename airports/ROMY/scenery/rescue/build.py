# SPDX-License-Identifier: GPL-3.0-or-later
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from airports.ROMY.scenery.cargo.details import plant, window  # noqa: E402
from airports.ROMY.scenery.jetway.geometry import SIDES, build  # noqa: E402

SPEC = json.loads((HERE / "spec.json").read_text())["design"]


def draw(p, lod):
    w, d = SPEC["main_footprint_m"]
    p["Hall"].box(0, 0, -0.8, w, d, 7.78)
    p["Roof"].box(0, 0, 6.98, 26.3, 18.33, 0.41, "roof")
    p["Dispatch"].box(0, 8.8, 5.72, 26.22, 0.59, 1.38, "band")
    p["Office"].box(17.16, -0.2, -0.8, 9.39, 15, 4.47)
    p["OfficeRoof"].box(17.16, -0.2, 3.67, 10.2, 15.79, 0.37, "band")
    p["Lookout"].box(6, -3, 7.38, 5.33, 5.46, 1.49)
    p["Lookout"].box(6, -3, 8.87, 5.55, 5.6, 2.31, "office")
    p["LookoutRoof"].box(6, -3, 11.18, 5.96, 5.96, 0.46)
    if lod == 3:
        p["Shutters"].box(0, 8.55, 0, 24, 0.14, 5.74, "vent")
        p["Windows"].box(17.16, 7.34, 1, 8, 0.12, 1.65, "office")
        return
    for i in range(4):
        x = -9 + 6 * i
        bottom = [0.02, 0.91, 0.87, 4.62][i]
        p["Bays"].box(x, 8.52, 0, 5.72, 0.11, 5.76, "rubber")
        p["Shutters"].box(x, 8.65, bottom, 5.65, 0.17, 5.79 - bottom, "vent")
        p["DispatchLights"].box(x, 9.12, 5.88, 2.13, 0.15, 0.13, "lamp")
        if lod < 2:
            window(p, lod, x, -8.5, 2, 2.69, 1.25, -1)
            for s in SIDES:
                p["Jambs"].box(x + s * 2.89, 8.73, 0, 0.19, 0.53, 5.8, "frame")
                p["Beacons"].box(x + s * 1.47, 9.13, 5.91, 0.29, 0.19, 0.18, "red")
                if not lod:
                    p["Guards"].drum(x + s * 2.64, 9.24, 0, 0.11, 1.16, "stripe", 8)
                    p["Tracks"].box(x + s * 2.77, 8.89, 0, 0.09, 0.16, 5.74, "roof")
            if not lod:
                p["Threshold"].box(x, 8.79, bottom, 5.67, 0.11, 0.11, "band")
                p["Lights"].box(x, 8.59, 0.21, 3.25, 0.06, 0.042, "lamp")
    for s in SIDES:
        window(p, lod, 6, -3 + s * 2.8, 8.88, 5.53, 2.24, s)
        window(p, lod, 6 + s * 2.775, -3, 8.88, 5.56, 2.24, s, True)
        if lod < 2:
            p["Aerials"].drum(6 + s * 2, -4.5, 11.64, 0.055, 3.37, "frame", 8)
            p["Trim"].box(0, -0.2 + s * 8.37, 6.15, 25.21, 0.39, 0.38, "band")
            p["Trim"].box(s * 12.53, 0, 6.15, 0.14, 17, 0.38, "band")
            for x in (14, 19.6):
                window(p, lod, x, -0.2 + s * 7.5, 0.96, 2.56, 1.67, s)
            if not lod:
                for y in (-5.8, 0, 5.8):
                    window(p, lod, s * 12.5, y, 3.2, 1.14, 1.51, s, True)
                for j in range(6):
                    p["LookoutFrames"].box(
                        3.25 + j * 1.1, -3 + s * 2.95, 8.85, 0.085, 0.093, 2.33, "frame"
                    )
        else:
            window(p, lod, 17.16, -0.2 + s * 7.5, 1, 8, 1.65, s)
    p["Entry"].box(16.72, 7.44, 0, 1.59, 0.29, 2.5, "frame", None, "office")
    p["Sign"].box(0, 9.11, 6.21, 4.8, 0.13, 0.74, "frame", None, "sign")
    plant(p, lod, -7, -4, 7.39)


build(HERE, draw)
