# /// script
# dependencies = ["shapely>=2.1","numpy","pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Low-speed rear axle fillets. Coordinates relative to the passenger terminal."""

import itertools
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ground"))
import numpy as np
import shapely as sh
from PIL import Image, ImageDraw
from rjsm_inputs import WORK
from sample import p2

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)


def load(path):
    return json.loads(path.read_text())


def road(src, names):
    batches = load(WORK / f"{src}/mesh.json")["batches"]
    return sh.union_all(
        [
            sh.Polygon(p)
            for name in names
            for p in batches[name + "_asphalt"]["triangles"]
        ]
    )


f = road("ground/f", ["Loop"])
fb = load(WORK / "ground/f/mesh.json")["batches"]
obstacles = sh.union_all(
    [sh.Polygon(t) for k in ("Verge_grass", "Walk_walk") for t in fb[k]["triangles"]]
)
e = road("access/e", ["TerminalDrive", "PublicRoad", "P2Gate", "P2Aisles"])
surfaces = sh.union_all([e, f]).buffer(0.0001).difference(obstacles)


def rect(left, r, y0, y1):
    return sh.Polygon([p2(x, y) for x, y in [(left, y0), (r, y0), (r, y1), (left, y1)]])


walls = sh.union_all([rect(29.8, 32.99, -6.01, -4.4), rect(39.01, 42.2, -6.01, -4.4)])
free = surfaces.difference(walls)


def path(points, radius):
    # Arc tangent to the inbound and outbound legs.
    prev = np.array(points[0], dtype=float)

    def straight(a, b):
        d = b - a
        for t in np.arange(0, 1, 0.15 / np.linalg.norm(d)):
            yield a + t * d, d / np.linalg.norm(d)

    for a, b, c in zip(points, points[1:], points[2:], strict=False):
        u, v = np.subtract(b, a), np.subtract(c, b)
        u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
        angle = math.atan2(u[0] * v[1] - u[1] * v[0], u.dot(v))
        if abs(angle) < 1e-5:
            continue
        cut = radius * math.tan(abs(angle) / 2)
        start = b - u * cut
        assert np.dot(start - prev, u) > 0, (a, b, c)
        yield from straight(prev, start)
        centre = start + math.copysign(radius, angle) * np.array([-u[1], u[0]])
        for t in np.linspace(0, angle, 1 + math.ceil(abs(angle) * radius / 0.1)):
            co, si = math.cos(t), math.sin(t)
            rot = np.array([[co, -si], [si, co]])
            yield centre + rot @ (start - centre), rot @ u
        prev = b + v * cut
    yield from straight(prev, np.array(points[-1]))


def run(points, r):
    coords = []
    for loc, u in path(points, r):
        side = 0.9 * np.array([-u[1], u[0]])
        a, b = loc - u, loc + 3.7 * u
        coords.append([a - side, b - side, b + side, a + side])
    polys = sh.polygons(coords)
    footprints = sh.union_all(
        [
            sh.convex_hull(sh.multipoints(np.concatenate([a, b])))
            for a, b in itertools.pairwise(coords)
        ]
    )
    return footprints, dict(
        hit=[
            list(g.bounds)
            for g in sh.get_parts(footprints.difference(free))
            if not g.is_empty
        ],
        radius=r,
        samples=len(polys),
        outside_m2=round(footprints.difference(free).area, 5),
        edge_clearance_m=round(footprints.distance(surfaces.boundary), 3),
        wall_clearance_m=round(footprints.distance(walls), 3),
    )


def gate(path):
    return [p2(*p) for p in path]


routes = {
    "P2_In": gate([(10, -12.9), (34.95, -12.5), (34.95, 8.55), (15, 8.55)]),
    "P2_Out": gate([(15, 6.6), (36.57, 6.6), (36.57, -16.1), (10, -16.5)]),
    "edge_In": gate([(10, -12.9), (34.8, -12.5), (34.8, 9.2), (15, 9.2)]),
    "edge_Out": gate([(15, 6.6), (37.2, 6.6), (37.2, -16.1), (10, -16.5)]),
    "Loop_In": [
        (-42, -214),
        (-28, -210.2),
        (-7.8, -203.8),
        (-14.5, -163),
        (-20.5, -127),
        (-22.5, -93),
        (-10, -88),
        (26, -74),
    ],
    "Loop_Out": [
        (-68, -93.5),
        (-19.2, -93.1),
        (-17.5, -127),
        (-11.5, -162),
        (-3.8, -206.5),
        (-28, -213.9),
        (-48, -218.7),
    ],
    "P1_Circuit": [
        (-21, -91),
        (51.7, -62.7),
        (59, -55.1),
        (58.9, -31),
        (52.4, -25.5),
        (-138.3, -25.2),
        (-148.8, -32.1),
        (-151.9, -42.4),
        (-147.1, -86.1),
        (-134.5, -92.1),
        (-21, -91.2),
    ],
}
results = {}
geoms = {}
for name, route in routes.items():
    geoms[name], results[name] = run(route, 5.3)
for key, result in results.items():
    if not key.startswith("edge"):
        assert result["outside_m2"] == 0, key
print(results)
(out / "turns.json").write_text(json.dumps(results, indent=2))
for view, x0, y0, x1, y1 in [
    ("gate", 65, -170, 116, -120),
    ("loop", -65, -226, 33, -70),
    ("circuit", -164, -102, 67, -15),
]:
    scale = min(1400 / (x1 - x0), 1050 / (y1 - y0))
    im = Image.new(
        "RGB", (round((x1 - x0) * scale), round((y1 - y0) * scale)), "#eaede1"
    )
    d = ImageDraw.Draw(im, "RGBA")

    def draw(shape, color, d=d, x0=x0, y1=y1, scale=scale):
        for g in sh.get_parts(shape):
            if g.is_empty or g.geom_type != "Polygon":
                continue
            for ring in [g.exterior, *g.interiors]:
                d.polygon(
                    [((x - x0) * scale, (y1 - y) * scale) for x, y in ring.coords],
                    fill=color if ring == g.exterior else "#eaede1",
                )

    draw(surfaces, "#50555b")
    draw(walls, "#ca5028")
    for i, (k, g) in enumerate(geoms.items()):
        if k.startswith("edge"):
            continue
        if (view == "circuit") != (k == "P1_Circuit"):
            continue
        draw(g, [(42, 206, 231, 178), (249, 186, 65, 180)][i % 2])
        draw(g.difference(free), "#ee1940")
    im.save(out / (view + ".png"))
