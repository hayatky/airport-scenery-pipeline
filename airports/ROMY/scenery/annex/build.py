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
    w, d, h = SPEC["width_m"], SPEC["depth_m"], SPEC["height_m"]
    p["Foundation"].box(0, 0, -0.8, w + 0.23, d + 0.23, 1.44, "frame")
    p["Shell"].box(0, 0, 0.64, w, d, h - 0.64)
    p["Roof"].box(0, 0, h, w + 0.91, d + 0.91, 0.23, "frame")
    p["Roof"].box(0, 0, h + 0.23, w - 0.34, d - 0.34, 0.13, "roof")
    p["Canopy"].box(0, -10.5, 3.44, 6.2, 3, 0.33, "band")
    p["Entry"].box(0, -9.86, 0.11, 4.56, 0.79, 3.33, "frame", "office")
    if lod == 3:
        for s in SIDES:
            for z in (1.04, 4.4):
                p["Windows"].box(0, s * 9.52, z, 33, 0.07, 1.52, "night")
        p["Plant"].box(-13.4, 0, 8.48, 6.3, 2.46, 1.43, "vent")
        return
    p["Cornice"].box(0, 0, h - 0.67, w + 0.28, d + 0.28, 0.64, "band")
    for s in SIDES:
        p["Entry"].box(s * 2.34, -9.79, 0, 0.34, 0.84, 3.52)
        p["Glass"].box(s * 1.03, -10.29, 0.115, 2.03, 0.045, 2.71, "glass")
    p["Entry"].box(0, -10.31, 2.86, 4.27, 0.13, 0.53, "frame", "sign")
    p["Entry"].box(0, -10.85, 0, 5.79, 2.1, 0.115, "roof")
    if lod < 2:
        for x in (-2.08, -1.06, 0, 1.06, 2.08):
            p["Jambs"].box(x, -10.34, 0.115, 0.09, 0.08, 2.74, "roof")
        p["Entry"].box(0, -10.35, 1.37, 4.16, 0.07, 0.09, "band")
        p["Entry"].box(0, -11.31, 3.37, 3.7, 0.21, 0.07, "lamp")
        for x in (-17.51, 17.51):
            for s in SIDES:
                p["Drains"].box(x, s * 9.68, 0.01, 0.15, 0.16, h, "roof")
    for j in range(3 if lod < 2 else 1):
        x = -15.67 + 2.26 * j if lod < 2 else -13.41
        unit = p["VentEast" if j == 2 else f"Plant{j}"]
        unit.box(
            x, 0, 8.48, 1.76 if lod < 2 else 6.28, 2.46, 1.43, "roof", "vent", "vent"
        )
        if not lod:
            for s in SIDES:
                unit.drum(x, s * 0.58, 9.91, 0.49, 0.046, "rubber", 12)
                for k in range(-2, 3):
                    unit.box(
                        x,
                        s * 0.58 + k * 0.154,
                        9.956,
                        0.93 - abs(k) * 0.108,
                        0.033,
                        0.027,
                        "band",
                    )
    for side in SIDES:
        for level, z in enumerate((1.04, 4.4)):
            for short in (False, True):

                def box(
                    part, u, t, b, width, depth, height, key, side=side, short=short
                ):
                    if short:
                        p[part].box(side * (18 + t), u, b, depth, width, height, key)
                    else:
                        p[part].box(u, side * (9.5 + t), b, width, depth, height, key)

                if lod == 2:
                    for k in SIDES:
                        box(
                            "Windows",
                            k * (4.6 if short else 9.6),
                            0.06,
                            z,
                            8 if short else 14,
                            0.09,
                            1.52,
                            "night",
                        )
                    continue
                n = 4 if short else 9
                span = 14.8 if short else 31.88
                for i in range(n):
                    u = span * (i / (n - 1) - 0.5)
                    if not short and side < 0 and not level and abs(u) < 3.33:
                        continue
                    if not short and side > 0 and -6.5 < u < 2.5:
                        continue
                    width = 2 if short else 2.25
                    box("Recess", u, 0.045, z, width, 0.12, 1.52, "office")
                    if not lod:
                        box(
                            "Glass",
                            u,
                            0.134,
                            z + 0.055,
                            width - 0.09,
                            0.028,
                            1.41,
                            "glass",
                        )
                        box(
                            "Sills",
                            u,
                            0.09,
                            z - 0.09,
                            width + 0.31,
                            0.49,
                            0.093,
                            "wall",
                        )
                        for k in (-1, 0, 1):
                            box(
                                "Mullions",
                                u + k * (width / 2 - 0.04),
                                0.16,
                                z,
                                0.065,
                                0.08,
                                1.52,
                                "frame",
                            )
                    elif not short:
                        box(
                            "Glass",
                            u,
                            0.135,
                            z + 0.04,
                            width - 0.08,
                            0.03,
                            1.44,
                            "glass",
                        )


if __name__ == "__main__":
    build(HERE, draw)
