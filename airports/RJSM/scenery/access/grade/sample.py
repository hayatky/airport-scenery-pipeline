# SPDX-License-Identifier: GPL-3.0-or-later
"""Sample GSI only at control points and critical thresholds."""

import concurrent.futures
import json
import math
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
home = here.parents[2]
layout = json.loads((home / "layout.json").read_text())["terminal"]
spec = json.loads((home / "scenery/annexes/dimensions.json").read_text())


def geo(x, y):
    r = math.radians(layout["heading_deg"])
    return round(layout["lon"] + (x * math.cos(r) + y * math.sin(r)) / 84512, 8), round(
        layout["lat"] + (y * math.cos(r) - x * math.sin(r)) / 111048, 8
    )


def p2(u, v):
    r = math.radians(25)
    return 60 + u * math.cos(r) - v * math.sin(r), -157 + u * math.sin(
        r
    ) + v * math.cos(r)


def points():
    for name, n in [("WestGarage", 5), ("WestUtility", 2)]:
        x, y, w, d, _ = spec[name]
        for tag, i, j in [
            ("C", 0, 0),
            ("SW", -1, -1),
            ("SE", 1, -1),
            ("NE", 1, 1),
            ("NW", -1, 1),
        ]:
            yield name + "_" + tag, x + i * w / 2, y + j * d / 2
        for j in range(n):
            u = x + (j - (n - 1) / 2) * w / (n + 0.22)
            for t in [-2.725, 0, 2.725]:
                yield f"{name}_door{j}_{t}", u + t, y + d / 2 + 0.135
            yield f"{name}_lead{j}", u, y + d / 2 + 4.5
        for side in [-1, 1]:
            yield f"{name}_wall{side}", x + side * w / 2, y
    for x in [-208, -155]:
        for y in [0, 18, 32]:
            yield f"E_{x}_{y}", x, y
    for i, (x, y) in enumerate(
        [(-202, 14), (-203, 22), (-201, 30), (-199, -6), (-158, -11), (-154, -21)]
    ):
        yield f"yard{i}", x, y
    for v in [-18, -14.35, -12, -9, -8.35, -6, -2, 3, 8]:
        yield f"gate{v}", *p2(36, v)
    for i, (x, y) in enumerate(
        [
            (-5, -205),
            (-6.3, -198),
            (-7.5, -192),
            (-9, -183),
            (-11, -173),
            (-15, -150),
            (-19, -127),
            (-20, -106),
            (-21, -97),
            (-21, -91),
        ]
    ):
        yield f"drive{i}", x, y


def query(p):
    key, x, y = p
    lon, lat = geo(x, y)
    url = f"https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php?lon={lon:.8f}&lat={lat:.8f}&outtype=JSON"
    doc = json.loads(subprocess.check_output(["curl", "--retry", "2", "-fsSL", url]))
    return key, dict(x=x, y=y, lon=lon, lat=lat, **doc)


if __name__ == "__main__":
    import sys

    dest = Path(sys.argv[1])
    if dest.exists():
        raise FileExistsError(dest)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        rows = dict(pool.map(query, points()))
    with dest.open("x") as file:
        json.dump(rows, file, indent=2, ensure_ascii=False)
