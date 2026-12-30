# SPDX-License-Identifier: GPL-3.0-or-later
"""Supplement the unchanged 15 east views. Coordinates are camera poses, not VEHX."""

import json
import math
import sys
from pathlib import Path


def views(*, mats=False):
    azimuth = 4.998856
    c, s = math.cos(math.radians(azimuth)), math.sin(math.radians(azimuth))
    rows = {}

    def add(name, eye, target):
        x, y, _ = eye
        dx, dy, dz = (b - a for a, b in zip(eye, target, strict=True))
        rows[name] = dict(
            eye_m=eye,
            target_m=target,
            lat=40.696501869 + (y * c - x * s) / 111048,
            lon=141.387776808 + (x * c + y * s) / 84512,
            true_heading=(azimuth + math.degrees(math.atan2(dx, dy))) % 360,
            pitch_up_deg=math.degrees(math.atan2(dz, math.hypot(dx, dy))),
            hfov_deg=65,
        )

    for i, y in enumerate((-19.93, -19.18, -18.43), 1):
        for key, z in (("level", 0.05), ("under", -0.15)):
            add(f"check-{key}-{i}", (34.3, y, z), (32.9851, y, z))
    for key, x in (("west", -16.65), ("middle", 0), ("east", 16.65)):
        add("low-" + key, (x, -22.1, -0.15), (x, -20.864, -0.15))
        add("front-" + key, (x, -24, 1.65), (x, -15, 1.65))
    if mats:
        rows = {k: v for k, v in rows.items() if k.startswith("front-")}
        for key, x in (("depart", -16.65), ("arrival", 16.65)):
            target = (x, -15.8, 0.15)
            add(key + "-near", (x, -18.45, 0.94), target)
            for side, offset in (("left", -2.5), ("right", 2.5)):
                add(key + "-" + side, (x + offset, -19, 1.5), target)
        add("mat-far", (0, -55, 3.5), (0, -15.8, 0.15))
    return rows


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x") as f:
        json.dump(views(), f, indent=2)
